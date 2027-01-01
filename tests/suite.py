#!/usr/bin/env python3
"""Runs every test in this repo, and leaves JUnit reports in tmp/junit.

  python3 tests/suite.py     run them all; exit 1 if anything fails

Each test file runs in a process of its own, several at once, and writes a
report of its own. A file that can't load, because it doesn't compile or an
import fails, writes none: its tests never ran, and the cycle must not take
that for a test that failed."""

import concurrent.futures
import importlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import traceback
import unittest
import xml.etree.ElementTree as ET

TESTS = pathlib.Path(__file__).resolve().parent
TOP = TESTS.parent
REPORTS = TOP / "tmp" / "junit"
# A Windows drive, where WSL puts it.
WINDOWS = re.compile(r"/mnt/[a-z](/|$)")
# What XML can't hold, such as a terminal's colours.
NOT_XML = re.compile("[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


class Results(unittest.TestResult):
    """Each test that ran, by its class and name, with how it ended and why."""

    def __init__(self):
        super().__init__()
        self.cases = {}

    def startTest(self, test):
        super().startTest(test)
        self.started = time.monotonic()
        self.cases.setdefault(test.id(), {"ended": None, "why": "", "seconds": 0})

    def stopTest(self, test):
        super().stopTest(test)
        self.cases[test.id()]["seconds"] = time.monotonic() - self.started

    def _ended(self, test, ended, why):
        # Something that breaks in setUpClass belongs to no test that started.
        case = self.cases.setdefault(test.id(), {"ended": None, "why": "", "seconds": 0})
        if case["ended"] != "failure":
            case["ended"] = ended
        case["why"] += why

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._ended(test, "failure", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err)
        self._ended(test, "failure", self._exc_info_to_string(err, test))

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self._ended(test, "failure", f"{subtest}\n{self._exc_info_to_string(err, test)}")

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._ended(test, "skipped", reason)

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._ended(test, "failure", "It was expected to fail, and passed.")


def write_report(name, file, cases):
    """One report: each case is its class, its name, how it ended, why, and
    how long it took."""
    suites = ET.Element("testsuites")
    suite = ET.SubElement(suites, "testsuite", name=name)
    for group, test, ended, why, seconds in cases:
        case = ET.SubElement(suite, "testcase", classname=group, name=test, file=file, time=f"{seconds:.3f}")
        if ended:
            why = NOT_XML.sub("", why)
            ET.SubElement(case, ended, message=(why.strip().splitlines() or [""])[-1]).text = why
    REPORTS.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(suites).write(REPORTS / f"{name}.xml", encoding="utf-8", xml_declaration=True)


def run_file(path):
    """Runs one test file's tests, in this process. Whether they passed."""
    module = ".".join(pathlib.Path(path).resolve().relative_to(TESTS).with_suffix("").parts)
    try:
        loaded = importlib.import_module(module)
    except BaseException:  # Whatever stops it loading, none of its tests ran.
        print(f"{path} can't load, so none of its tests ran:\n{traceback.format_exc()}")
        return False
    loader = unittest.TestLoader()
    # A step called tester_writes is no test.
    loader.testMethodPrefix = "test_"
    results = Results()
    loader.loadTestsFromModule(loaded).run(results)
    write_report(module, path, [(*test.rpartition(".")[::2], case["ended"], case["why"], case["seconds"])
                                for test, case in results.cases.items()])
    for test, case in results.cases.items():
        if case["ended"] == "failure":
            print(f"FAILED {test}\n{case['why']}")
    print(f"{path}: {results.testsRun} run, {sum(case['ended'] == 'failure' for case in results.cases.values())} failed")
    return results.wasSuccessful()


def run_launcher():
    """Runs the launcher's tests, a shell script that says each test's name as
    it starts, and any that failed. Whether they passed, and what it said."""
    ran = subprocess.run(["sh", "tests/launcher"], cwd=TOP, capture_output=True, text=True, check=False)
    names = re.findall(r"^TEST (.+)$", ran.stdout, re.MULTILINE)
    why = {}
    for line in re.findall(r"^FAILED (.+)$", ran.stderr, re.MULTILINE):
        name = max((each for each in names if line.startswith(f"{each}: ")), key=len, default=None)
        if name:
            why.setdefault(name, []).append(line[len(name) + 2:])
    write_report("launcher", "tests/launcher",
                 [("launcher", name, "failure" if name in why else None, "\n".join(why.get(name, [])), 0) for name in names])
    return ran.returncode == 0, f"{ran.stderr}tests/launcher: {len(names)} run, {len(why)} failed"


def in_its_own_process(path):
    ran = subprocess.run([sys.executable, "-B", __file__, path], cwd=TOP, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, errors="replace", check=False)
    return ran.returncode == 0, ran.stdout.rstrip()


def without_windows_folders(path):
    """The PATH without the folders of Windows that WSL adds to it. No test
    needs a program from there, and WSL takes so long over each file in them
    that looking for programs more than doubled the suite's time."""
    return os.pathsep.join(folder for folder in path.split(os.pathsep) if not WINDOWS.match(folder))


def run_all():
    shutil.rmtree(REPORTS, ignore_errors=True)
    files = sorted(path.relative_to(TOP).as_posix() for path in TESTS.rglob("test_*.py"))
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        waiting = [pool.submit(run_launcher), *(pool.submit(in_its_own_process, path) for path in files)]
        ended = [each.result() for each in waiting]
    # What failed is said last, where it is looked for.
    for passed, said in sorted(ended, key=lambda each: not each[0]):
        print(said)
    return all(passed for passed, _ in ended)


if __name__ == "__main__":
    if "WSL_DISTRO_NAME" in os.environ:
        os.environ["PATH"] = without_windows_folders(os.environ["PATH"])
    sys.exit(not (run_file(sys.argv[1]) if sys.argv[1:] else run_all()))

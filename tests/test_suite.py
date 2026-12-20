"""The suite's own command: it runs every test in the repo, and leaves a JUnit
report that names each test that ran, its file and how it ended."""

import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree

SUITE = pathlib.Path(__file__).resolve().parent / "suite.py"

MIXED = """import unittest


class Till(unittest.TestCase):
    def test_passes(self):
        pass

    def test_fails(self):
        self.fail("no <cards> \\x1b[31m")

    def test_breaks(self):
        raise ValueError("the drawer is stuck")

    @unittest.skip("not now")
    def test_is_skipped(self):
        pass

    def test_fails_in_part(self):
        with self.subTest(coin="penny"):
            self.fail("no pennies")

    def tester_is_no_test(self):
        self.fail("ran")
"""
PASSES = "import unittest\n\n\nclass Door(unittest.TestCase):\n    def test_opens(self):\n        pass\n"


class TheSuite(unittest.TestCase):
    def setUp(self):
        self.repo = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo)
        self.write("tests/launcher", 'echo "TEST the image is checked"\n')
        shutil.copy(SUITE, self.repo / "tests" / "suite.py")

    def write(self, path, text):
        (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / path).write_text(text)

    def run_suite(self):
        ran = subprocess.run([sys.executable, "tests/suite.py"], cwd=self.repo, capture_output=True, text=True, check=False)
        self.output = ran.stdout + ran.stderr
        self.cases = {}
        for report in (self.repo / "tmp" / "junit").glob("*.xml"):
            for case in xml.etree.ElementTree.parse(report).iter("testcase"):
                self.cases[case.get("name")] = (next((each.tag for each in case), "passed"), case.get("file"))
        return ran.returncode

    def test_every_test_is_named_with_its_file_and_how_it_ended(self):
        self.write("tests/test_till.py", MIXED)

        self.assertNotEqual(self.run_suite(), 0)

        self.assertEqual(self.cases, {
            "test_passes": ("passed", "tests/test_till.py"), "test_fails": ("failure", "tests/test_till.py"),
            "test_breaks": ("failure", "tests/test_till.py"), "test_is_skipped": ("skipped", "tests/test_till.py"),
            "test_fails_in_part": ("failure", "tests/test_till.py"),
            "the image is checked": ("passed", "tests/launcher")})

    def test_tests_in_the_acceptance_folder_run_too(self):
        self.write("tests/acceptance/test_door.py", PASSES)

        self.assertEqual(self.run_suite(), 0, self.output)

        self.assertEqual(self.cases["test_opens"], ("passed", "tests/acceptance/test_door.py"))

    def test_a_file_that_cant_load_fails_the_suite_and_is_in_no_report(self):
        self.write("tests/test_till.py", "import no_such_till\n")
        self.write("tests/test_door.py", PASSES)

        self.assertNotEqual(self.run_suite(), 0)

        self.assertEqual(set(self.cases), {"test_opens", "the image is checked"})
        self.assertIn("no_such_till", self.output.strip().splitlines()[-1])

    def test_a_launcher_test_that_fails_is_named_with_why(self):
        self.write("tests/launcher", 'echo "TEST the image is checked"\necho "TEST the key is safe"\n'
                                     'echo "FAILED the key is safe: it was: printed" >&2\nexit 1\n')

        self.assertNotEqual(self.run_suite(), 0)

        self.assertEqual(self.cases, {"the image is checked": ("passed", "tests/launcher"),
                                      "the key is safe": ("failure", "tests/launcher")})

    def test_a_launcher_that_stops_without_naming_a_test_fails_the_suite(self):
        self.write("tests/launcher", 'echo "TEST the image is checked"\nexit 3\n')

        self.assertNotEqual(self.run_suite(), 0)

    def test_a_report_from_an_earlier_run_is_gone(self):
        self.write("tests/test_door.py", PASSES)
        self.run_suite()
        (self.repo / "tests" / "test_door.py").unlink()

        self.assertEqual(self.run_suite(), 0, self.output)

        self.assertEqual(set(self.cases), {"the image is checked"})


if __name__ == "__main__":
    unittest.main()

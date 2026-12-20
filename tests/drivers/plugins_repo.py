"""A clone of this repo, small enough to run its whole suite in a moment: the
real suite command, DSL and drivers, with one unit test and one launcher test
in place of the many."""

import re
import shutil

from drivers import readable
from drivers.shop import TOP, Shop

SUITE = "python3 tests/suite.py"
REPORTS = "tmp/junit/*.xml"
TESTS = ["tests/acceptance", "tests/dsl"]
TEST_FILE = "tests/acceptance/test_till.py"

LAUNCHER_TESTS = 'echo "TEST the till opens"\n'
UNIT_TEST = """import unittest


class Till(unittest.TestCase):
    def test_it_opens(self):
        self.assertTrue(True)
"""
STEPS_FILE = "tests/dsl/till.py"
STEPS = """class TillDSL:
    def pay_by_card(self):
        '''The customer pays by card.'''
        self.driver.pay_by_card()
"""
TEST = """from dsl.scenario import Scenario
from dsl.{steps} import TillDSL


class Till(TillDSL, Scenario):
    def {test}(self{closing}:
        self.pay_by_card()
"""
KINDS = {
    "for missing behaviour": {"steps": "till", "closing": ")"},
    "that does not compile": {"steps": "till", "closing": ""},
    "that cannot load": {"steps": "no_such_steps", "closing": ")"}}
DRIVER = "tests/drivers/__init__.py"


class PluginsClone(Shop):
    def __init__(self):
        super().__init__()
        self.git("rm", "-q", "-r", ".")
        for path in ("bin", "tests/dsl", "tests/drivers"):
            shutil.copytree(TOP / path, self.checkout / path, ignore=shutil.ignore_patterns("__pycache__"))
        for path in (".gitignore", "tests/suite.py"):
            if (TOP / path).exists():
                shutil.copy(TOP / path, self.checkout / path)
        self.write("tests/launcher", LAUNCHER_TESTS)
        self.write("tests/test_till.py", UNIT_TEST)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "plugins")
        self.first = self.head()

    def _scenario_job(self, capability, scenario, story):
        return self._job(capability, story, scenario={"name": scenario, "text": f"Scenario: {scenario}"},
                         may_read=TESTS, may_edit=TESTS, may_not_read=["tests/drivers"])


class PluginsRepoDriver:
    def start_plugins_story(self):
        self.clone = PluginsClone()
        self.to_close.append(self.clone)
        code = self.clone._run("start", self.clone._scenario_job("tester", "Pay by card", "ABC12345"),
                               "--suite", SUITE, "--reports", REPORTS)
        assert code == 0, self.clone.output

    def run_tester_on_plugin_scenario(self, test, which):
        written = {TEST_FILE: TEST.format(test=test, **KINDS[which]), STEPS_FILE: STEPS}
        self.clone.tester_will("mkdir -p tests/acceptance\n" + "".join(
            f"cat > {path} <<'TEXT'\n{text}TEXT\n" for path, text in written.items()))
        self.clone.red()

    def tester_changed_only_tests_and_the_dsl(self):
        changed = self.clone.changed()
        theirs = all(path.startswith(tuple(f"{folder}/" for folder in TESTS)) for path in changed)
        return bool(changed) and theirs and readable.behind_the_dsl(self.clone.checkout) == []

    def step_the_failure_says_is_missing(self):
        missing = re.search(r"not built yet: the driver can't (\w+)", self.clone.output)
        return missing.group(1) if missing else None

    def build_plugin_scenario(self, leaving_the_test):
        does = "raise __import__('unittest').SkipTest('not now')" if leaving_the_test == "skipped" else "pass"
        self.clone.write(DRIVER, f"{self.clone.holds(DRIVER)}\n    def pay_by_card(self):\n        {does}\n")
        self.clone.built()

    def how_the_cycle_says_it_ended(self, test):
        said = self.clone.output
        if self.clone.said("never ran"):
            return "never ran"
        if self.clone.code == 0 and self.clone.said("The suite fails with the new test") and test in said:
            return "failed"
        hidden = re.search(rf"^  .*\b{test}: (.+)$", said, re.MULTILINE)
        return hidden.group(1) if hidden else "passed" if self.clone.code == 0 else said

    def ways_the_tester_could_see_behind_the_dsl(self):
        return readable.behind_the_dsl(TOP)

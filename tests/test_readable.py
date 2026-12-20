"""What counts as a way to see behind the DSL, in the files the tester reads."""

import pathlib
import shutil
import tempfile
import unittest

from drivers import readable


class WhatTheTesterReads(unittest.TestCase):
    def setUp(self):
        self.repo = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo)

    def sees(self, path, text):
        (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / path).write_text(text)
        return readable.behind_the_dsl(self.repo)

    def test_a_step_that_hands_over_to_the_driver_shows_nothing(self):
        self.assertEqual(self.sees("tests/dsl/till.py", "class TillDSL:\n    def pay(self):\n        self.driver.pay()\n"), [])

    def test_a_test_made_of_steps_shows_nothing(self):
        self.assertEqual(self.sees("tests/acceptance/test_till.py",
                                   "import unittest\n\nfrom dsl.scenario import Scenario\nfrom dsl.till import TillDSL\n"), [])

    def test_a_step_that_could_do_the_work_itself_is_named(self):
        self.assertEqual(self.sees("tests/dsl/till.py", "import subprocess\nfrom pathlib import Path\n"),
                         ["tests/dsl/till.py imports subprocess", "tests/dsl/till.py imports pathlib"])

    def test_an_import_inside_a_step_is_named_too(self):
        self.assertEqual(self.sees("tests/dsl/till.py", "def pay():\n    import os.path\n"),
                         ["tests/dsl/till.py imports os.path"])

    def test_a_test_that_goes_round_the_dsl_is_named(self):
        self.assertEqual(self.sees("tests/acceptance/test_till.py", "from drivers.shop import Shop\n"),
                         ["tests/acceptance/test_till.py imports drivers.shop"])

    def test_only_the_scenario_every_test_starts_from_opens_the_driver(self):
        self.assertEqual(self.sees("tests/dsl/scenario.py", "from drivers import Driver\n"), [])
        self.assertEqual(self.sees("tests/dsl/scenario.py", "from drivers.shop import Shop\n"),
                         ["tests/dsl/scenario.py imports drivers.shop"])


if __name__ == "__main__":
    unittest.main()

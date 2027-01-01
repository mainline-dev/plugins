"""Mainline story F4849E6F: the app asks the developer about a step that is
theirs to decide whenever the main agent runs it, however its name is
quoted."""

import unittest

from drivers.shop import Shop

READ = "Anyone can read any receipt"


class AQuotedStepThatIsMineToDecide(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_a_quoted_unfixed_step_still_asks(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100), migrations=["migrate"])
        self.shop.scenario_is_committed("cards")
        self.shop.follows_a_trunk()
        self.shop.security_will_find(READ)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)

        for step in ("'unfixed' 1", '"unfixed" 1', "un'fixed' 1"):
            with self.subTest(step=step):
                self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} {step}"), "ask")
                self.assertTrue(self.shop.said(READ))

    def test_other_quoted_steps_that_are_mine_still_ask(self):
        self.shop.has_a_remote()
        self.shop.start()

        for step, more in (("start", " job.json --suite ./suite"), ("agree", ""), ("drop", ""), ("stop", ""), ("wrong", " build")):
            for quoted in (f"'{step}'", f'"{step}"'):
                with self.subTest(quoted=quoted):
                    self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} {quoted}{more}"), "ask")

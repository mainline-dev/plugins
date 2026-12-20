"""Mainline story 42538CFA: a tester whose test is broken is told why."""

from dsl.cycle import CycleDSL
from dsl.scenario import Scenario


class ATesterWhoseTestIsBrokenIsToldWhy(CycleDSL, Scenario):
    def test_the_test_doesnt_compile(self):
        self.start_story()

        self.run_tester(writing="a test that does not compile")

        self.assertFalse(self.cycle_went_on())
        self.assertFalse(self.agent_may_edit_the_code())
        self.run_tester(writing="a good test")
        self.assertIn("syntax error", self.failure_given_to_the_tester().lower())
        self.assertTrue(self.agent_may_edit_the_code())

    def test_the_test_fails_for_the_wrong_reason(self):
        self.start_story()
        self.run_tester(writing="a test with a typo")

        self.send_the_test_back(writing="a good test")

        self.assertIn("not found", self.failure_given_to_the_tester())
        self.build_scenario()
        self.commit_scenario("take cards")
        self.assertEqual(self.commits_of_the_story(),
                         ["test for take cards", "corrected test for take cards", "take cards"])

"""Mainline story: my coding agent makes the refactorings I pick, inside the
cycle."""

from dsl.cycle import CycleDSL
from dsl.scenario import Scenario


class MyCodingAgentMakesTheRefactoringsIPickInsideTheCycle(CycleDSL, Scenario):
    def test_the_coding_agent_makes_a_picked_refactoring(self):
        self.start_story()
        self.run_tester(writing="a good test")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.suggest_refactorings(["Extract the card check", "Rename the till"])
        self.pick_refactoring("Extract the card check")
        self.assertFalse(self.agent_may_edit_the_code())
        jobs_before = self.refactorer_jobs_started()

        self.start_refactoring("Extract the card check")

        self.assertTrue(self.cycle_went_on())
        self.assertTrue(self.agent_may_edit_the_code())
        self.assertEqual(self.refactorer_jobs_started(), jobs_before)

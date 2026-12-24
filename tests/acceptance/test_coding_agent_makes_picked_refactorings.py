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

    def test_a_refactoring_must_pass_before_its_committed(self):
        self.start_story()
        self.run_tester(writing="a good test")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.suggest_refactorings(["Extract the card check"])
        self.pick_refactoring("Extract the card check")
        self.start_refactoring("Extract the card check")
        commits_before = self.commits_of_the_story()

        for failing in ("the linter", "the suite"):
            with self.subTest(failing=failing):
                self.make_refactoring("Extract the card check", failing=failing)

                self.commit_refactoring("Extract the card check")

                self.assertFalse(self.cycle_went_on())
                self.assertEqual(self.commits_of_the_story(), commits_before)
                self.assertTrue(self.cycle_showed_what_failed(failing))

    def test_a_refactorings_commit_is_marked_as_the_agents(self):
        self.start_story()
        self.run_tester(writing="a good test")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.suggest_refactorings(["Extract the card check"])
        self.pick_refactoring("Extract the card check")
        self.start_refactoring("Extract the card check")
        self.make_refactoring("Extract the card check")
        commits_before = self.commits_of_the_story()

        self.commit_refactoring("Extract the card check")

        self.assertTrue(self.cycle_went_on())
        commits_after = self.commits_of_the_story()
        self.assertEqual(commits_after[:-1], commits_before)
        self.assertTrue(
            self.last_commit_is_only_the_refactoring("Extract the card check"))
        self.assertTrue(self.last_commit_has_the_storys_id())
        self.assertIn("Mainline-Agent: claude-code", self.last_commit_trailers())

    def test_a_refactoring_cant_change_acceptance_tests(self):
        self.start_story()
        self.run_tester(writing="a good test")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.suggest_refactorings(["Extract the card check"])
        self.pick_refactoring("Extract the card check")
        self.start_refactoring("Extract the card check")
        self.assertTrue(self.agent_may_edit_the_code())

        self.change_acceptance_test()

        self.assertTrue(self.cycle_refused_the_change())
        self.assertTrue(self.acceptance_test_is_as_committed())
        self.assertTrue(self.agent_may_edit_the_code())

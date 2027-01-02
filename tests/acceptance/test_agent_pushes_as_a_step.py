"""Mainline story: my agent pushes as a step of its cycle, and a trunk that
moved doesn't stop it."""

from dsl.cycle import CycleDSL
from dsl.pushing import PushingDSL
from dsl.scenario import Scenario


class MyAgentPushesAsAStepOfItsCycle(CycleDSL, PushingDSL, Scenario):
    def test_trunk_moved_while_the_checks_ran(self):
        self.start_story_on_a_trunk()
        self.run_tester(writing="a good test")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.trunk_moves(writing="engine/refunds.txt")
        self.trunk_will_move_while_the_suite_runs(writing="engine/tips.txt")

        self.push_story()

        self.assertTrue(self.cycle_went_on(), self.what_the_cycle_said())
        self.assertFalse(self.cycle_asked_the_developer())
        self.assertEqual(self.commits_on_trunk()[-4:], ["trunk writes engine/refunds.txt", "trunk writes engine/tips.txt",
                                                        "[ABC12345] test for take cards", "[ABC12345] take cards"])
        self.assertTrue(self.suite_passed_on_what_trunk_has())

    def test_a_conflict_stops_for_me(self):
        self.start_story_on_a_trunk()
        self.run_tester(writing="a good test")
        self.agent_also_writes("engine/receipts.txt")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.trunk_moves(writing="engine/pay.txt")
        self.trunk_moves(writing="engine/receipts.txt")

        self.push_story()

        self.assertFalse(self.cycle_went_on())
        self.assertEqual(self.files_the_question_names(), ["engine/pay.txt", "engine/receipts.txt"])
        self.assertEqual(self.commits_on_trunk()[-2:], ["trunk writes engine/pay.txt", "trunk writes engine/receipts.txt"])

    def test_a_red_trunk_holds_the_push(self):
        self.start_story_on_a_trunk()
        self.run_tester(writing="a good test")
        self.build_scenario()
        self.commit_scenario("take cards")
        self.trunk_turns_red(writing="engine/refunds.txt")

        self.push_story()

        self.assertFalse(self.cycle_went_on())
        self.assertEqual(self.commits_on_trunk()[-1], "trunk writes engine/refunds.txt")
        self.assertIn("Trunk is red", self.what_the_cycle_said())
        self.assertIn("trunk writes engine/refunds.txt", self.what_the_cycle_said())

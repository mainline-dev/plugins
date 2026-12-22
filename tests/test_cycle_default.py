"""Mainline story A6876094, "By default, my coding agent builds and a blind
tester writes the acceptance tests": the tester goes first, its test is seen
to fail before anything is built, and then the main agent builds. It changes
the code itself and has the cycle run the linter and the suite, with no
builder specialist. The tests stay the tester's throughout."""

import unittest

from drivers.shop import Shop


class ByDefaultTheMainAgentBuilds(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")

    # The tester goes first.

    def test_no_code_changes_before_the_testers_test(self):
        self.shop.start(reports=True)

        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("tester"))

    def test_code_changed_round_the_hook_before_the_test_stops_the_tester(self):
        self.shop.start(reports=True)
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.tester_will_test_for("cards")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.runs("tester"), [])

    # Red before building.

    def test_a_test_that_already_passes_lets_nothing_be_built(self):
        self.shop.start(reports=True)
        self.shop.tester_will_test_for("cash")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertNotEqual(self.shop.built(), 0)

    def test_once_the_test_fails_the_main_agent_may_change_the_code(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.assertIsNone(self.shop.edits("checks/wiring/till.sh"))

    # My agent builds and runs the tests.

    def test_the_main_agent_builds_and_the_cycle_runs_the_linter_and_the_suite(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=200))
        self.shop.scenario_is_red("cards")
        ran = self.shop.order()
        self.shop.write("engine/pay.txt", "takes cash\n\ttakes cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.order()[len(ran):], ["lint", "suite"])
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        tests, code = self.shop.all_commits()
        self.assertEqual(self.shop.git("show", "--name-only", "--format=", tests).split(), ["checks/cards.sh"])
        self.assertEqual(self.shop.git("show", "--name-only", "--format=", code).split(), ["engine/pay.txt"])
        self.assertEqual(self.shop.git("show", "HEAD:engine/pay.txt"), "takes cash\n  takes cards\n")
        self.assertIn("Mainline-Agent: claude-code", self.shop.git("show", "-s", "--format=%B", code))

    def test_a_build_the_suite_refuses_stays_red_and_is_tried_again(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cheques\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("the till refused cards"))
        self.assertNotEqual(self.shop.commit(), 0)
        self.assertIsNone(self.shop.edits("engine/pay.txt"))

        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_a_build_the_linter_refuses_never_reaches_the_suite(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100))
        self.shop.scenario_is_red("cards")
        runs = self.shop.suite_runs()
        self.shop.write("engine/pay.txt", "takes cash and cards " + "x" * 100 + "\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("engine/pay.txt: line too long"))
        self.assertEqual(self.shop.suite_runs(), runs)

    def test_a_change_after_the_suite_passed_is_run_again_before_the_commit(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.built()

        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.shop.write("engine/pay.txt", "takes cash, cards and coins\n")
        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_code_changed_after_green_passed_cant_be_committed(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        head = self.shop.head()
        self.shop.write("engine/pay.txt", "takes cash, cards and coins\n")

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertTrue(self.shop.said("engine/pay.txt"))
        self.assertEqual(self.shop.head(), head)

    def test_a_stray_file_removed_after_green_is_left_out_of_the_commit(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.write("core", "a crash dump\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.shop.git("rm", "--cached", "-q", "core")
        (self.shop.checkout / "core").unlink()

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertNotIn("core", self.shop.git("log", "--name-only", "--format=", f"{self.shop.first}..HEAD").split())

    def test_a_migration_the_main_agent_wrote_waits_for_the_developer(self):
        self.shop.start(reports=True, migrations=["engine/migrations"])
        self.shop.scenario_is_red("cards")
        runs = self.shop.suite_runs()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.write("engine/migrations/001_cards.txt", "add cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertEqual(self.shop.agree(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    # The tests stay the tester's.

    def test_the_tests_cant_be_edited_while_the_main_agent_builds(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

        self.assertEqual(self.shop.edits("checks/cards.sh"), "deny")
        self.assertTrue(self.shop.said("tester"))
        self.assertEqual(self.shop.edits(".git/mainline-cycle/story.json"), "deny")

    def test_a_build_that_changed_the_tests_is_refused(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        runs = self.shop.suite_runs()
        self.shop.write("checks/cards.sh", "true\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("checks/cards.sh"))
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_red_tells_the_coding_agent_to_build(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

        self.assertIn("coding agent", self.shop.output)
        self.assertNotIn("builder", self.shop.output)

    def test_green_offers_no_builder_job(self):
        help_text = self.shop.help_for("green")
        self.assertNotIn("job", help_text)
        self.assertNotIn("--say", help_text)

    def test_even_a_previously_issued_builder_job_cannot_run(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.builder_will_add("cards")

        self.assertNotEqual(self.shop.green(), 0, self.shop.output)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\n")

        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_a_builder_specialist_is_not_run_over_the_main_agents_changes(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.builder_will_add("coins")

        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])


if __name__ == "__main__":
    unittest.main()

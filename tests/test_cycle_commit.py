"""Mainline story E69F117C, scenario "A green scenario is committed": once the
linter and the full suite pass, that scenario is committed on its own."""

import unittest

from drivers.shop import Shop


class AGreenScenarioIsCommitted(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")

    def test_a_scenario_is_committed_once_the_suite_passes(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.agent_adds("cards")

        self.assertEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.commit("take cards"), 0)

        self.assertEqual(self.shop.commits(), [
            f"[ABC12345] test for take cards\n\nMainline-Agent: claude-code\nMainline-Tester-Run: {run}",
            "[ABC12345] take cards\n\nMainline-Agent: claude-code"])
        tests, code = self.shop.all_commits()
        self.assertEqual(self.shop.git("show", "--name-only", "--format=", tests).split(), ["checks/cards.sh"])
        self.assertEqual(self.shop.git("show", "--name-only", "--format=", code).split(), ["engine/pay.txt"])
        self.assertEqual(self.shop.changed(), [])

    def test_each_scenario_has_a_commit_of_its_own(self):
        self.shop.start(reports=True)
        for word in ("cards", "invoices"):
            self.shop.scenario_is_red(word, f"Pay by {word}")
            self.shop.agent_adds(word)
            self.shop.built()
            self.shop.commit(f"take {word}")

        self.assertEqual([message.splitlines()[0] for message in self.shop.commits()],
                         ["[ABC12345] test for take cards", "[ABC12345] take cards",
                          "[ABC12345] test for take invoices", "[ABC12345] take invoices"])

    def test_the_next_scenario_waits_for_the_commit(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.shop.built()

        self.assertNotEqual(self.shop.red("Pay by invoice"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_nothing_is_committed_while_the_suite_fails(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.assertNotEqual(self.shop.commit(), 0)
        self.shop.agent_adds("coins")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commits(), [])

    def test_what_is_committed_is_what_the_suite_passed_on(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.shop.built()
        self.shop.write("engine/pay.txt", "takes nothing\n")

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits(), [])

    def test_the_developers_own_files_are_not_committed(self):
        self.shop.write("notes.txt", "half an idea")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.shop.built()
        self.shop.commit()

        self.assertEqual(self.shop.changed(), ["notes.txt"])

    def test_a_commit_the_repository_refuses_can_be_tried_again(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.shop.built()
        self.shop.refuse_commits("too many words")

        self.assertNotEqual(self.shop.commit("take any card at all"), 0)
        self.assertTrue(self.shop.said("too many words"))
        self.shop.allow_commits()

        self.assertEqual(self.shop.commit("take cards"), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_the_linter_runs_before_the_suite_each_time(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=200))
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.shop.built()

        self.assertEqual(self.shop.order(), ["lint", "suite"] * 3)

    def test_the_tester_is_given_the_linter_to_run_inside_its_run(self):
        lint = self.shop.linter_wants(allowed=200)
        self.shop.start(reports=True, lint=lint)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.shop.built()

        self.assertEqual(self.shop.runs("tester")[0]["linter"], lint)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_a_story_with_no_linter_gives_the_tester_none(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

        self.assertIsNone(self.shop.runs("tester")[0]["linter"])

    def test_a_story_starts_only_from_code_the_linter_passes(self):
        self.shop.write("engine/old.txt", "takes cheques " + "x" * 100)
        self.shop.git("add", "-A")
        self.shop.git("commit", "-q", "-m", "old")

        self.assertNotEqual(self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100)), 0)
        self.assertTrue(self.shop.said("engine/old.txt: line too long"))
        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.runs("tester"), [])

    def test_a_story_starts_only_from_code_the_linter_would_leave_alone(self):
        self.shop.write("engine/old.txt", "\ttakes cheques\n")
        self.shop.git("add", "-A")
        self.shop.git("commit", "-q", "-m", "old")

        self.assertNotEqual(self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100)), 0)
        self.assertTrue(self.shop.said("engine/old.txt"))
        self.assertEqual(self.shop.changed(), [])

    def test_what_the_linter_corrects_is_committed(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=200))
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash\n\ttakes cards\n")
        self.shop.built()

        self.assertEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.git("show", "HEAD:engine/pay.txt"), "takes cash\n  takes cards\n")
        self.assertEqual(self.shop.changed(), [])

    def test_code_the_linter_refuses_goes_back_to_the_agent_without_the_suite(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100))
        self.shop.scenario_is_red("cards")
        runs = self.shop.suite_runs()
        self.shop.write("engine/pay.txt", "takes cash and cards " + "x" * 100)

        self.assertNotEqual(self.shop.built(), 0)
        self.assertIn("engine/pay.txt: line too long", self.shop.output)
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertNotEqual(self.shop.commit(), 0)

        self.shop.write("engine/pay.txt", "takes cash and cards")
        self.assertEqual(self.shop.built(), 0)

    def test_a_test_the_linter_refuses_goes_back_to_the_tester_with_only_that(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100))
        self.shop.tester_will_write("checks/cards.sh", "grep -q cards engine/pay.txt # " + "x" * 100)

        self.assertNotEqual(self.shop.red(), 0)
        self.assertNotEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.runs("builder"), [])

        self.shop.tester_will_test_for("cards")
        self.assertEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.runs("tester")[1]["lint"], "checks/cards.sh: line too long\n")
        self.assertIsNone(self.shop.runs("tester")[1]["note"])

    def test_another_scenarios_tester_is_not_told_what_the_linter_said(self):
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100))
        self.shop.tester_will_write("checks/cards.sh", "grep -q cards engine/pay.txt # " + "x" * 100)
        self.shop.red("Pay by card")
        self.shop.tester_will_test_for("invoices")

        self.assertEqual(self.shop.red("Pay by invoice"), 0)
        self.assertIsNone(self.shop.runs("tester")[1]["lint"])
        self.assertEqual(self.shop.changed(), ["checks/invoices.sh"])

    def test_a_file_the_agent_deleted_is_gone_from_the_commit(self):
        self.shop.write("engine/old.txt", "takes cheques\n")
        self.shop.git("add", "-A")
        self.shop.git("commit", "-q", "-m", "old")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=200))
        self.shop.scenario_is_red("cards")
        (self.shop.checkout / "engine/old.txt").unlink()
        self.shop.agent_adds("cards")

        self.assertEqual(self.shop.built(), 0)
        self.shop.commit()
        self.assertEqual(self.shop.changed(), [])
        self.assertNotIn("engine/old.txt", self.shop.git("ls-files"))


if __name__ == "__main__":
    unittest.main()

"""Mainline story 618CB3FC, "My coding agent makes the refactorings I pick,
inside the cycle": once the refactorer has suggested refactorings and the
developer has picked, the main agent makes each one itself. The cycle lets it
change the code, with no refactorer's job to make the change. A refactoring
the linter or the suite refuses is shown to it, and isn't committed. The
tests stay the tester's while it is made. Each refactoring is a commit of its
own, which says the agent made it."""

import unittest

from drivers.shop import Shop


class TheMainAgentMakesTheRefactoringsPicked(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100), migrations=["migrate"])
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)

    def suggested(self, *names):
        self.shop.refactorer_will_suggest(*names)
        self.assertEqual(self.shop.suggest(), 0, self.shop.output)

    # Mainline story FB1745E7: the team chose whether its agent asks which to
    # make, or makes them all, and the refactorer's job says which.

    def test_the_agent_is_told_to_ask_which_to_make(self):
        for told in ("ask_me", None):
            self.shop.refactorer_will_suggest("Extract Function", "Rename Variable")
            self.assertEqual(self.shop.suggest(refactorings=told), 0, self.shop.output)

            self.assertTrue(self.shop.said("Ask the developer which of these to make"))
            self.assertFalse(self.shop.said("without asking"))

    def test_the_agent_of_a_team_that_wants_them_all_is_told_not_to_ask(self):
        self.shop.refactorer_will_suggest("Extract Function", "Rename Variable")
        self.assertEqual(self.shop.suggest(refactorings="make_them_all"), 0, self.shop.output)

        self.assertFalse(self.shop.said("Ask the developer"))
        self.assertTrue(self.shop.said("Make every one of these without asking"))
        self.assertTrue(self.shop.said("mainline-cycle drop"))

    def test_nothing_is_asked_or_made_when_nothing_was_suggested(self):
        for told in ("ask_me", "make_them_all"):
            self.shop.refactorer_will_suggest()
            self.assertEqual(self.shop.suggest(refactorings=told), 0, self.shop.output)

            self.assertTrue(self.shop.said("The refactorer suggested nothing"))
            self.assertFalse(self.shop.said("Ask the developer"))
            self.assertFalse(self.shop.said("without asking"))

    def test_one_that_fails_is_given_up_and_the_rest_are_still_made(self):
        self.shop.refactorer_will_suggest("Extract Function", "Rename Variable")
        self.shop.suggest(refactorings="make_them_all")
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash\n")
        self.assertNotEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.drop(), 0, self.shop.output)

        self.made(2)
        self.assertEqual(self.shop.commit("rename variable"), 0, self.shop.output)

        self.assertEqual(self.shop.commits()[-1], "[ABC12345] rename variable\n\nMainline-Agent: claude-code")
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash, takes cards\n")

    # The coding agent makes a picked refactoring.

    def test_starting_one_lets_the_main_agent_change_the_code(self):
        self.suggested("Extract Function", "Rename Variable")
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")

        self.assertEqual(self.shop.tidies(2), 0, self.shop.output)

        self.assertTrue(self.shop.said("Rename Variable"))
        self.assertFalse(self.shop.said("Extract Function"))
        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.assertEqual(len(self.shop.runs("refactorer")), 1)

    def test_one_that_was_not_suggested_is_not_started(self):
        self.assertNotEqual(self.shop.tidies(1), 0)
        self.suggested("Extract Function")

        for number in (0, 2, -1):
            self.assertNotEqual(self.shop.tidies(number), 0, number)
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")

    def test_none_starts_while_a_scenario_is_unfinished(self):
        self.suggested("Extract Function")
        self.shop.scenario_is_red("invoices", "Pay by invoice")

        self.assertNotEqual(self.shop.tidies(1), 0)
        self.assertTrue(self.shop.said("Commit it first"))

    def test_a_second_one_waits_for_the_first(self):
        self.suggested("Extract Function", "Rename Variable")
        self.shop.tidies(1)

        self.assertNotEqual(self.shop.tidies(2), 0)
        self.assertTrue(self.shop.said("Commit it first"))

    # A refactoring must pass before it's committed.

    def test_a_refactoring_the_linter_refuses_is_not_committed(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        runs = self.shop.suite_runs()
        self.shop.write("engine/pay.txt", "takes cash and cards " + "x" * 100 + "\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("engine/pay.txt: line too long"))
        self.assertTrue(self.shop.said("The linter refuses the refactoring"))
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertNotEqual(self.shop.commit("extract function"), 0)

    def test_a_refactoring_the_suite_refuses_is_not_committed(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("the till refused cards"))
        self.assertTrue(self.shop.said("The suite fails with the refactoring"))
        self.assertFalse(self.shop.said("older acceptance test"))
        self.assertNotEqual(self.shop.commit("extract function"), 0)
        self.assertEqual(len(self.shop.all_commits()), 2)

    def test_a_refactoring_that_was_refused_is_put_right_and_checked_again(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash\n")
        self.shop.built()
        ran = self.shop.order()

        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.shop.write("engine/pay.txt", "takes cash,\ttakes cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.order()[len(ran):], ["lint", "suite"])
        self.assertTrue(self.shop.said("commit the refactoring"))
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash,  takes cards\n")

    def test_a_refactoring_that_writes_a_migration_is_refused(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        runs = self.shop.suite_runs()
        self.shop.write("migrate/1.sql", "drop table orders\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("migrate/1.sql"))
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertNotEqual(self.shop.agree(), 0)

    def test_a_refactoring_needs_no_failing_test(self):
        self.suggested("Extract Function")
        self.shop.suite_stops_reporting()
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash, takes cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_a_refactoring_that_changed_nothing_is_not_checked(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        ran = self.shop.order()

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Nothing has changed"))
        self.assertTrue(self.shop.said("mainline-cycle drop"))
        self.assertEqual(self.shop.order(), ran)
        self.assertNotEqual(self.shop.commit("extract function"), 0)
        self.assertIsNone(self.shop.edits("engine/pay.txt"))

    def test_a_refactoring_that_was_undone_is_not_checked(self):
        self.suggested("Extract Function")
        self.made(1)
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Nothing has changed"))
        self.assertNotEqual(self.shop.commit("extract function"), 0)
        self.assertEqual(len(self.shop.all_commits()), 2)

    def test_a_refactoring_that_changed_nothing_can_be_given_up(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.built()

        self.assertEqual(self.shop.drop(), 0, self.shop.output)
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertEqual(self.shop.tidies(1), 0, self.shop.output)

    # A refactoring can't change acceptance tests.

    def test_the_tests_cant_be_edited_while_a_refactoring_is_made(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)

        self.assertEqual(self.shop.edits("checks/cards.sh"), "deny")
        self.assertTrue(self.shop.said("tester"))

    def test_a_refused_edit_doesnt_send_the_agent_to_the_tester(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)

        self.shop.edits("checks/cards.sh")

        self.assertTrue(self.shop.said("A refactoring changes no test"))
        self.assertFalse(self.shop.said("mainline-cycle red"))

    def test_the_tester_doesnt_run_over_a_refactoring_being_made(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash, takes cards\n")
        runs = len(self.shop.runs("tester"))

        self.assertNotEqual(self.shop.red("Pay by invoice"), 0)

        self.assertTrue(self.shop.said("Commit it first"))
        self.assertTrue(self.shop.said("mainline-cycle drop"))
        self.assertEqual(len(self.shop.runs("tester")), runs)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash, takes cards\n")
        self.assertIsNone(self.shop.edits("engine/pay.txt"))

    def test_the_tester_doesnt_run_over_a_refactoring_that_was_refused(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash\n")
        self.shop.built()
        runs = len(self.shop.runs("tester"))

        self.assertNotEqual(self.shop.red("Pay by invoice"), 0)

        self.assertTrue(self.shop.said("mainline-cycle drop"))
        self.assertEqual(len(self.shop.runs("tester")), runs)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\n")
        self.assertIsNone(self.shop.edits("engine/pay.txt"))

    def test_the_tester_doesnt_run_over_a_refactoring_that_passed(self):
        self.suggested("Extract Function")
        self.made(1)
        runs = len(self.shop.runs("tester"))

        self.assertNotEqual(self.shop.red("Pay by invoice"), 0)

        self.assertEqual(len(self.shop.runs("tester")), runs)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash, takes cards\n")
        self.assertEqual(self.shop.commit("extract function"), 0, self.shop.output)

    def test_a_refactoring_that_changed_a_test_is_refused(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        ran = self.shop.order()
        self.shop.write("engine/pay.txt", "takes cash, takes cards\n")
        self.shop.write("checks/cards.sh", "true\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Only the tester changes these"))
        self.assertTrue(self.shop.said("checks/cards.sh"))
        self.assertFalse(self.shop.said("engine/pay.txt"))
        self.assertEqual(self.shop.order(), ran)
        self.assertNotEqual(self.shop.commit("extract function"), 0)
        self.assertEqual(len(self.shop.all_commits()), 2)

    def test_a_refactoring_is_checked_once_the_test_is_put_back(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.write("engine/pay.txt", "takes cash, takes cards\n")
        was = self.shop.holds("checks/cards.sh")
        self.shop.write("checks/cards.sh", "true\n")
        self.shop.built()

        self.shop.write("checks/cards.sh", was)
        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_a_refactoring_that_adds_a_test_is_refused(self):
        self.suggested("Extract Function")
        self.shop.tidies(1)
        self.shop.write("checks/coins.sh", "true\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("checks/coins.sh"))

    # A refactoring's commit is marked as the agent's.

    def made(self, number, text="takes cash, takes cards\n"):
        self.shop.tidies(number)
        self.shop.write("engine/pay.txt", text)
        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_a_refactoring_that_passes_is_a_commit_of_its_own(self):
        self.suggested("Extract Function", "Rename Variable")
        self.made(2)

        self.assertEqual(self.shop.commit("rename variable"), 0, self.shop.output)

        self.assertEqual(self.shop.commits()[-1], "[ABC12345] rename variable\n\nMainline-Agent: claude-code")
        self.assertEqual(len(self.shop.all_commits()), 3)
        self.assertEqual(self.shop.files_in("HEAD"), ["engine/pay.txt"])
        self.assertEqual(self.shop.changed(), [])

    def test_the_commit_names_the_agent_that_made_the_refactoring(self):
        self.suggested("Extract Function")
        self.shop.main_agent_is("codex")
        self.made(1)

        self.shop.commit("extract function")

        self.assertEqual(self.shop.commits()[-1], "[ABC12345] extract function\n\nMainline-Agent: codex")

    def test_the_same_one_is_not_made_twice(self):
        self.suggested("Extract Function", "Rename Variable")
        self.made(1)
        self.shop.commit("extract function")

        self.assertNotEqual(self.shop.tidies(1), 0)
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertEqual(self.shop.tidies(2), 0, self.shop.output)

    def test_one_that_was_dropped_can_be_made_again(self):
        self.suggested("Extract Function")
        self.made(1)
        self.assertEqual(self.shop.drop(), 0, self.shop.output)

        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash and cards\n")
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertEqual(self.shop.tidies(1), 0, self.shop.output)

    def test_a_change_after_the_suite_passed_is_run_again_before_the_commit(self):
        self.suggested("Extract Function")
        self.made(1)
        self.shop.write("engine/pay.txt", "takes cash; takes cards\n")

        self.assertNotEqual(self.shop.commit("extract function"), 0)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("extract function"), 0, self.shop.output)
        self.assertEqual(self.shop.holds_at("HEAD", "engine/pay.txt"), "takes cash; takes cards\n")


if __name__ == "__main__":
    unittest.main()

"""Mainline story 5C829ACA, "My coding agent makes all the refactorings I
pick, then runs the suite once": a refactoring changes no behaviour, so each
is checked by the linter and the tests nearest it, and committed. The whole
suite runs once, after the last. Until it has passed, nothing is pushed."""

import unittest

from drivers.shop import Shop

THREE = ("Extract Function", "Rename Variable", "Inline Function")
TILL = "takes cash\ntakes cards\n"  # what the till says once the scenario is built
NO_CASH = "takes cards\n"  # what the till says once a refactoring has broken the older test for cash


class RefactoringsMadeTogether(unittest.TestCase):
    def setUp(self, draft=None):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        if draft:
            self.shop.write("draft.txt", draft)
        # Only the whole suite sees that one file needs another.
        self.shop.write("checks/pair.sh", "! test -f engine/needs.txt || test -f engine/needed.txt\n")
        self.shop.git("add", "checks/pair.sh")
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100), migrations=["migrate"])
        self.shop.scenario_is_committed("cards")
        self.before = len(self.shop.all_commits())
        self.suggested()

    def suggested(self, refactorings="ask_me"):
        self.shop.refactorer_will_suggest(*THREE)
        self.assertEqual(self.shop.suggest(refactorings=refactorings), 0, self.shop.output)

    def makes(self, number, **files):
        """The agent makes one of the three and commits it: each writes a
        file of its own, and any others it is told, by name."""
        self.assertEqual(self.shop.tidies(number), 0, self.shop.output)
        for name, text in {f"{number}": "tidy\n", **files}.items():
            self.shop.write(f"engine/{name}.txt", text)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(THREE[number - 1].lower()), 0, self.shop.output)

    def refactorings(self):
        """The refactorings committed, by the first line of each commit."""
        return [said.splitlines()[0].removeprefix("[ABC12345] ") for said in self.shop.commits()[self.before:]]

    # Several refactorings take one suite run

    def test_several_refactorings_take_one_suite_run(self):
        ran = self.shop.suite_runs()

        for number in (1, 2, 3):
            self.makes(number)
        self.assertEqual(self.shop.suite_runs(), ran)
        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.suite_runs(), ran + 1)
        self.assertEqual(self.refactorings(), ["extract function", "rename variable", "inline function"])

    # The refactoring that breaks the suite is dropped

    def make_three(self, breaks, **more):
        """All three are made, and that one breaks the older test for cash.
        More says what else each of them writes, by its number."""
        for number in (1, 2, 3):
            self.makes(number, **({"pay": NO_CASH} if number == breaks else {}), **more.get(f"n{number}", {}))

    def test_the_refactoring_that_breaks_the_suite_is_dropped(self):
        self.make_three(breaks=2)

        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.refactorings(), ["extract function", "inline function"])
        self.assertEqual(self.shop.holds("engine/pay.txt"), TILL)
        self.assertEqual(self.shop.changed(), [])
        self.assertTrue(self.shop.said("Dropped Rename Variable, because this test fails with it: Till cash"))
        self.assertTrue(self.shop.said("Tell the developer"))
        self.assertTrue(self.shop.said("The whole suite passes"))

    def test_the_suite_runs_again_on_what_is_left(self):
        self.make_three(breaks=2)
        ran = self.shop.suite_runs()

        self.shop.built()

        # On all three, on the first, on the first two, then without the second.
        self.assertEqual(self.shop.suite_runs(), ran + 4)

    def test_the_first_or_the_last_can_be_the_one_dropped(self):
        for breaks, left in ((1, ["rename variable", "inline function"]), (3, ["extract function", "rename variable"])):
            with self.subTest(breaks=breaks):
                self.doCleanups()
                self.setUp()
                self.make_three(breaks=breaks)

                self.assertEqual(self.shop.built(), 0, self.shop.output)
                self.assertEqual(self.refactorings(), left)
                self.assertEqual(self.shop.holds("engine/pay.txt"), TILL)

    def test_one_that_was_dropped_can_be_made_again(self):
        self.make_three(breaks=2)
        self.shop.built()

        self.assertNotEqual(self.shop.tidies(1), 0)
        self.assertNotEqual(self.shop.tidies(3), 0)
        self.assertEqual(self.shop.tidies(2), 0, self.shop.output)

    def test_none_is_dropped_when_the_suite_fails_without_them(self):
        self.make_three(breaks=None)
        self.shop.suite_fails_whatever_is_there()

        self.assertNotEqual(self.shop.built(), 0)

        self.assertEqual(len(self.refactorings()), 3)
        self.assertEqual(self.shop.changed(), [])
        self.assertIn("without the refactorings too", self.shop.asked()[0]["question"])

    def test_the_developer_is_asked_when_a_later_one_needs_the_one_that_broke_it(self):
        later = {"the same line": {"n3": {"pay": "takes cards, by chip\n"}},
                 "the suite": {"n2": {"needed": "x\n"}, "n3": {"needs": "x\n"}}}
        for needs, more in later.items():
            with self.subTest(needs=needs):
                self.doCleanups()
                self.setUp()
                self.make_three(breaks=2, **more)
                was = self.shop.head()

                self.assertNotEqual(self.shop.built(), 0)

                self.assertEqual(self.shop.head(), was)
                self.assertEqual(self.shop.changed(), [])
                self.assertIn("Rename Variable", self.shop.asked()[0]["question"])
                self.assertIn("drop", self.shop.steps_the_answers_name())
                self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} drop"), "ask")
                self.assertTrue(self.shop.said("Rename Variable, Inline Function"))

                self.assertEqual(self.shop.drop(), 0, self.shop.output)
                self.assertEqual(self.refactorings(), ["extract function"])
                self.assertEqual(self.shop.changed(), [])
                self.assertEqual(self.shop.holds("engine/pay.txt"), TILL)

    def test_giving_one_up_keeps_those_committed_before_it(self):
        self.makes(1)
        self.shop.tidies(2)
        self.shop.write("engine/2.txt", "half done\n")

        self.assertEqual(self.shop.drop(), 0, self.shop.output)

        self.assertEqual(self.refactorings(), ["extract function"])

    def test_one_cut_off_while_it_drops_finishes_when_it_is_run_again(self):
        for cut_off in (self.cut_off_at_the_rebase, self.cut_off_at_the_linter):
            with self.subTest(cut_off=cut_off.__name__):
                self.doCleanups()
                self.setUp()
                self.make_three(breaks=2)
                cut_off()
                self.assertNotEqual(self.shop.built(), 0)

                self.assertEqual(self.shop.built(), 0, self.shop.output)

                self.assertEqual(self.refactorings(), ["extract function", "inline function"])
                self.assertEqual(self.shop.changed(), [])

    def cut_off_at_the_rebase(self):
        self.shop.next_rebase_cuts_the_cycle_off()

    def cut_off_at_the_linter(self):
        self.shop.next_lint_cuts_the_cycle_off()

    def test_a_file_of_the_developers_own_is_still_there(self):
        self.doCleanups()
        self.setUp(draft="the developer's own\n")
        self.make_three(breaks=2)

        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.holds("draft.txt"), "the developer's own\n")

    # Nothing is pushed before the suite passes

    def test_nothing_is_pushed_before_the_suite_passes(self):
        self.shop.has_a_remote()
        self.makes(1)

        self.assertFalse(self.shop.pushes_to_trunk())
        self.assertTrue(self.shop.said("Run the suite: mainline-cycle green"))

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_nothing_is_pushed_when_the_suite_failed_on_them(self):
        self.shop.has_a_remote()
        self.makes(1)
        self.shop.suite_fails_whatever_is_there()
        self.assertNotEqual(self.shop.built(), 0)

        self.assertFalse(self.shop.pushes_to_trunk())

    def test_one_committed_with_git_itself_is_not_pushed_either(self):
        self.shop.has_a_remote()
        self.assertEqual(self.shop.tidies(1), 0, self.shop.output)
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)
        self.shop.write("engine/1.txt", "tidy\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.shop.git("add", "-A")
        self.shop.git("commit", "-q", "-m", "[ABC12345] extract function")

        self.assertFalse(self.shop.pushes_to_trunk())
        self.assertTrue(self.shop.said("mainline-cycle commit"))

        self.shop.git("reset", "-q", "--soft", "HEAD^")
        self.assertEqual(self.shop.commit("extract function"), 0, self.shop.output)
        self.assertFalse(self.shop.pushes_to_trunk())
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_no_other_step_is_taken_before_the_suite_passes(self):
        self.shop.follows_a_trunk()
        self.makes(1)
        others = {"red": self.shop.red, "review": self.shop.review, "suggest": self.shop.suggest,
                  "secure": self.shop.secure, "rebase": self.shop.rebase}

        for name, step in others.items():
            with self.subTest(step=name):
                self.assertNotEqual(step(), 0)
                self.assertTrue(self.shop.said("Run the suite: mainline-cycle green"))
                self.assertLessEqual({"green", "tidy"}, self.shop.steps_it_can_take())
                self.assertFalse(self.shop.steps_it_can_take() & set(others))

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)

    def test_the_suite_passing_on_a_newer_trunk_is_enough(self):
        self.shop.follows_a_trunk()
        self.makes(1)
        self.shop.trunk_moves("engine/other.txt", "a mate's\n")
        self.shop.rebases_by_hand()
        ran = self.shop.suite_runs()

        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.suite_runs(), ran + 1)
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_the_story_owes_the_suite_until_it_passes(self):
        self.makes(1)
        self.assertNotEqual(self.shop.stop(), 0)
        self.assertIn("refactoring", self.shop.still_owed())

        self.shop.built()
        self.shop.where()
        self.assertNotIn("refactoring", self.shop.still_owed())

    # It works the same when my team makes them all

    def test_it_works_the_same_when_my_team_makes_them_all(self):
        self.suggested(refactorings="make_them_all")
        self.assertTrue(self.shop.said("Once the last is committed, run the whole suite once: mainline-cycle green"))
        ran = self.shop.suite_runs()

        for number in (1, 2, 3):
            self.makes(number)
        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.suite_runs(), ran + 1)
        self.assertEqual(len(self.refactorings()), 3)

    def test_an_agent_that_asks_which_to_make_is_told_the_same(self):
        self.suggested(refactorings="ask_me")

        self.assertTrue(self.shop.said("Once the last is committed, run the whole suite once: mainline-cycle green"))

    # Each refactoring is checked before the next

    def test_each_refactoring_is_checked_before_the_next(self):
        self.shop.tidies(1)
        self.shop.write("engine/1.txt", "tidy\n")
        ran = len(self.shop.order())

        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.order()[ran:], ["lint"])
        told = self.shop.output[self.shop.output.index("Before you commit it, run the tests for the files it changed"):]
        self.assertIn("engine/1.txt", told)
        self.assertNotIn("engine/pay.txt", told)
        self.assertNotEqual(self.shop.tidies(2), 0)
        self.assertEqual(self.shop.commit("extract function"), 0, self.shop.output)
        self.assertEqual(self.shop.tidies(2), 0, self.shop.output)


if __name__ == "__main__":
    unittest.main()

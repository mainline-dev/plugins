"""Trunk moves on while a story is worked. Between scenarios, the cycle
rebases the story's commits onto it and carries on from them."""

import unittest

from drivers.shop import Shop


class TrunkMovesOn(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")

    def test_the_cycle_carries_on_to_the_next_scenario_after_a_clean_rebase(self):
        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual("refunds cash\n", self.shop.holds("engine/refunds.txt"))
        self.shop.tester_will_test_for("coins")
        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)

    def test_the_story_is_known_by_its_rebased_commits(self):
        self.shop.rebase()

        self.assertEqual(self.shop.review(), 0, self.shop.output)


class TheRebasedResultIsChecked(unittest.TestCase):
    """The linter and the whole suite run on the rebased commits, and the
    cycle carries on from them only if both pass."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=80))
        self.shop.scenario_is_committed("cards")
        self.was = self.shop.head()
        self.ran = len(self.shop.order())

    def test_the_linter_and_the_suite_run_on_the_rebased_result(self):
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.assertEqual(["lint", "suite"], self.shop.order()[self.ran:])

    def test_a_rebased_result_the_suite_fails_stops_with_the_checkout_as_it_was(self):
        self.shop.trunk_moves("checks/refunds.sh", "grep -q refunds engine/pay.txt\n")

        self.assertNotEqual(self.shop.rebase(), 0)
        self.assertEqual(self.was, self.shop.head())
        self.assertEqual([], self.shop.changed())
        self.assertTrue(self.shop.said("Ask the developer"), self.shop.output)

    def test_a_rebased_result_the_linter_refuses_stops_with_the_checkout_as_it_was(self):
        self.shop.trunk_moves("engine/refunds.txt", "refunds " + "cash, " * 20 + "\n")

        self.assertNotEqual(self.shop.rebase(), 0)
        self.assertEqual(self.was, self.shop.head())
        self.assertEqual([], self.shop.changed())

    def test_the_cycle_goes_on_from_where_it_was_after_either_stops_it(self):
        self.shop.trunk_moves("checks/refunds.sh", "grep -q refunds engine/pay.txt\n")
        self.shop.rebase()

        self.shop.tester_will_test_for("coins")
        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)


class TrunkChangesWhatACommitChanges(unittest.TestCase):
    """Trunk changed the same line as one of the story's commits, so fixing
    the rebase would change what that commit does."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\n")
        self.was = self.shop.head()

    def test_it_stops_naming_the_commit_and_says_to_ask_the_developer(self):
        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertTrue(self.shop.said(f"{self.was[:12]} [ABC12345] take cards"), self.shop.output)
        self.assertTrue(self.shop.said("Ask the developer"), self.shop.output)

    def test_the_checkout_is_left_as_it_was_and_the_cycle_goes_on_from_it(self):
        self.shop.rebase()

        self.assertEqual(self.was, self.shop.head())
        self.assertEqual([], self.shop.changed())
        self.shop.tester_will_test_for("coins")
        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)


class ACommitTheCycleDidntMake(unittest.TestCase):
    """Someone commits by hand on top of the cycle's last commit."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.commits_by_hand("note it", {"engine/notes.txt": "by hand\n"})

    def test_the_next_step_stops_and_says_so(self):
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertTrue(self.shop.said("a commit here that the cycle didn't make"), self.shop.output)

    def test_a_rebase_stops_and_says_so_without_rebasing(self):
        was = self.shop.head()

        self.assertNotEqual(self.shop.rebase(), 0)
        self.assertTrue(self.shop.said("a commit here that the cycle didn't make"), self.shop.output)
        self.assertEqual(was, self.shop.head())

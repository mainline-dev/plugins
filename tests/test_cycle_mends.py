"""Mainline story CBF77EC8, "My agent's cycle mends the faults it knows, and
asks me one thing about the rest": a fault with one safe way on is mended
without anybody being asked, and the cycle carries on."""

import unittest

from drivers.shop import Shop


class TheSameCommitsAfterARebase(unittest.TestCase):
    """Trunk moved on, and the story's commits were put onto it with git
    itself, so each has a new hash and holds the same change."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()

    # The same commits after a rebase.

    def test_the_next_step_is_taken_from_the_commits_as_they_are_now(self):
        self.shop.tester_will_test_for("coins")

        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)
        self.assertEqual("refunds cash\n", self.shop.holds("engine/refunds.txt"))

    def test_the_story_is_known_by_its_commits_as_they_are_now(self):
        self.assertEqual(self.shop.review(), 0, self.shop.output)

    def test_the_suite_runs_on_them_before_the_cycle_carries_on(self):
        ran = self.shop.suite_runs()

        self.shop.review()

        self.assertEqual(self.shop.suite_runs(), ran + 1)

    def test_the_cycle_ends_on_them_once_they_are_pushed(self):
        self.shop.pushes()
        self.shop.mainline_will_answer(200, trunk="green")

        self.assertEqual(self.shop.stop(), 0, self.shop.output)
        self.assertEqual(self.shop.sent_to_mainline()["body"], {"commit": self.shop.head()})

    def test_a_commit_by_hand_on_top_of_them_still_stops_the_cycle(self):
        self.shop.commits_by_hand("note it", {"engine/notes.txt": "by hand\n"})
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_a_commit_whose_change_is_another_now_still_stops_the_cycle(self):
        self.shop.write("engine/pay.txt", "takes cash\ntakes  cards\n")
        self.shop.git("commit", "-q", "-a", "--amend", "--no-edit", "--no-verify")
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_a_commit_that_says_something_else_now_still_stops_the_cycle(self):
        self.shop.git("commit", "-q", "--amend", "-m", "[ABC12345] take cards, and more", "--no-verify")
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)

    def test_something_changed_in_the_checkout_as_well_still_stops_the_cycle(self):
        self.shop.write("engine/pay.txt", "takes anything\n")

        self.assertNotEqual(self.shop.review(), 0)
        self.assertEqual(self.shop.runs("reviewer"), [])


class CommitsPutOntoATrunkTheyFailOn(unittest.TestCase):
    """What trunk gained breaks the story's commits, which git put onto it
    without a conflict."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("checks/refunds.sh", "grep -q refunds engine/pay.txt\n")
        self.shop.rebases_by_hand()

    def test_the_cycle_stops_and_leaves_the_commits_as_they_are(self):
        head = self.shop.head()
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertEqual(head, self.shop.head())
        self.assertEqual(len(self.shop.runs("tester")), 1)


class TrunkPulledInWithGitItself(unittest.TestCase):
    """Trunk moved on, and was pulled into the checkout with git itself
    where none of the story's commits needed to move."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)

    def test_the_cycle_carries_on_before_the_storys_first_commit(self):
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(), 0, self.shop.output)

    def test_the_cycle_carries_on_once_the_storys_commits_are_on_trunk(self):
        self.shop.scenario_is_committed("cards")
        self.shop.pushes()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()

        self.assertEqual(self.shop.review(), 0, self.shop.output)

    def test_a_commit_trunk_doesnt_have_still_stops_the_cycle(self):
        self.shop.commits_by_hand("note it", {"engine/notes.txt": "by hand\n"})
        self.shop.tester_will_test_for("cards")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.runs("tester"), [])

    def test_a_checkout_put_back_to_an_older_commit_still_stops_the_cycle(self):
        self.shop.scenario_is_committed("cards")
        self.shop.git("reset", "-q", "--hard", "HEAD^")

        self.assertNotEqual(self.shop.review(), 0)
        self.assertEqual(self.shop.runs("reviewer"), [])


class ARebaseWithGitItselfWhileAScenarioIsInHand(unittest.TestCase):
    """The story's commits moved while a test was waiting to be built for."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.scenario_is_red("coins", "Pay by coins")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.git("pull", "-q", "--rebase", "--autostash")

    def test_the_cycle_stops_at_the_next_step(self):
        self.shop.agent_adds("coins")

        self.assertNotEqual(self.shop.built(), 0)

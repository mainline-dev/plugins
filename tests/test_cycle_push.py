"""Mainline story 2E36E723: the cycle pushes a story's commits to trunk as a
step of its own. What it does when it isn't trunk that moved."""

import unittest

from drivers.shop import Shop


class PushingAStory(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()

    def works_a_story(self, *play):
        self.shop.play_has(*play)
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.before = self.shop.trunk_is_at()

    def test_a_trunk_that_stayed_where_it_was_gets_the_commits_the_suite_passed_on(self):
        self.works_a_story()
        ran = self.shop.suite_runs()

        self.assertEqual(self.shop.push(), 0, self.shop.output)

        self.assertEqual(self.shop.trunk_is_at(), self.shop.head())
        self.assertEqual(self.shop.suite_runs(), ran)

    def test_a_push_git_refuses_says_why_and_is_not_tried_again(self):
        self.works_a_story()
        self.shop.trunk_refuses_pushes(saying="trunk is frozen for the release")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertEqual(self.shop.output.count("trunk is frozen for the release"), 1)

    def test_a_remote_that_does_not_answer_gets_no_push(self):
        self.works_a_story()
        self.shop.remote_is_out_of_reach()

        self.assertNotEqual(self.shop.push(), 0)
        self.assertTrue(self.shop.said("nothing was pushed"), self.shop.output)

    def test_a_commit_that_is_not_the_storys_is_not_pushed_along_with_it(self):
        self.shop.commits_by_hand("half an idea", {"engine/notes.txt": "mine\n"})
        self.works_a_story()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("half an idea"), self.shop.output)

    def test_a_push_cut_off_as_it_rebased_finishes_when_it_is_run_again(self):
        self.works_a_story()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.next_rebase_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.push(), 0, self.shop.output)
        self.assertEqual(self.shop.trunk_is_at(), self.shop.head())

    def test_nothing_is_pushed_before_the_plays_security_check(self):
        self.works_a_story("builder", "security")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("security check"), self.shop.output)

    def test_the_security_check_still_counts_once_the_same_changes_are_on_a_newer_trunk(self):
        self.works_a_story("builder", "security")
        self.assertEqual(self.shop.secure(), 0, self.shop.output)
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")

        self.assertEqual(self.shop.push(), 0, self.shop.output)

        self.shop.where()
        self.assertNotIn("security", self.shop.still_owed())

    def test_the_app_does_not_ask_before_it(self):
        self.works_a_story()

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} push"), "allow")

    def test_a_conflict_the_cycle_cant_settle_names_the_files_too(self):
        self.works_a_story()
        self.shop.trunk_moves("checks/cards.sh", "grep -q visa engine/pay.txt\n")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.shop.git("rev-parse", "origin/master").strip())
        self.assertIn("checks/cards.sh", self.shop.asked()[0]["question"])
        self.assertIn("checks/cards.sh", self.shop.why_it_stopped().partition("Question:")[0])


if __name__ == "__main__":
    unittest.main()

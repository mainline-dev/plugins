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
        self.shop.trunk_is("green")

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

    def test_why_git_refused_a_push_is_said_without_what_signs_in_to_the_remote(self):
        self.works_a_story()
        self.shop.trunk_refuses_pushes(saying="unable to access https://mate:letmein@example.com/shop.git")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertTrue(self.shop.said("example.com/shop.git"), self.shop.output)
        self.assertNotIn("letmein", self.shop.output)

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

    def test_a_commit_the_cycle_did_not_make_is_not_pushed_for_naming_the_story(self):
        self.shop.commits_by_hand("[ABC12345] half an idea", {"engine/notes.txt": "mine\n"})
        self.works_a_story()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("half an idea"), self.shop.output)

    def test_the_commits_of_a_story_an_older_plugin_began_are_the_developers_to_push(self):
        self.shop.commits_by_hand("[ABC12345] half an idea", {"engine/notes.txt": "mine\n"})
        self.works_a_story()
        self.shop.story_was_begun_by_an_older_plugin()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("half an idea"), self.shop.output)
        self.assertTrue(self.shop.said("take cards"), self.shop.output)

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

    def test_a_conflict_that_settled_itself_has_the_security_check_read_the_story_again_first(self):
        self.works_a_story("builder", "security")
        self.assertEqual(self.shop.secure(), 0, self.shop.output)
        self.shop.trunk_moves("engine/pay.txt", "takes cash\ntakes cheques\n")
        now = self.shop.trunk_is_at()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), now)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cheques\ntakes cards\n")
        self.assertTrue(self.shop.said("security check hasn't read the story since"), self.shop.output)

    def test_the_app_does_not_ask_before_it(self):
        self.works_a_story()

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} push"), "allow")

    def test_a_team_that_asks_before_each_push_has_it_wait_for_the_developers_yes(self):
        self.works_a_story()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        now = self.shop.trunk_is_at()
        self.shop.team_asks_before_each_push()

        self.assertNotEqual(self.shop.push(), 0)
        self.assertEqual(self.shop.trunk_is_at(), now)
        self.assertTrue(self.shop.said("mainline-cycle push-agreed"), self.shop.output)

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} push-agreed"), "ask")
        self.assertEqual(self.shop.push_agreed(), 0, self.shop.output)
        self.assertEqual(self.shop.trunk_is_at(), self.shop.head())

    def test_the_developers_yes_gets_nothing_past_a_red_trunk(self):
        self.works_a_story()
        self.shop.trunk_is("red", broken_by=self.before, ask_first=True)

        self.assertNotEqual(self.shop.push_agreed(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("Trunk is red"), self.shop.output)

    def test_a_conflict_the_cycle_cant_settle_names_the_files_too(self):
        self.works_a_story()
        self.shop.trunk_moves("checks/cards.sh", "grep -q visa engine/pay.txt\n")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.shop.git("rev-parse", "origin/master").strip())
        self.assertIn("checks/cards.sh", self.shop.asked()[0]["question"])
        self.assertIn("checks/cards.sh", self.shop.why_it_stopped().partition("Question:")[0])

    def test_a_trunk_the_story_broke_itself_gets_the_push_that_mends_it(self):
        self.works_a_story()
        self.assertEqual(self.shop.push(), 0, self.shop.output)
        self.shop.trunk_is("red", broken_by=self.shop.trunk_is_at())
        self.shop.scenario_is_committed("coins")

        self.assertEqual(self.shop.push(), 0, self.shop.output)

        self.assertEqual(self.shop.trunk_is_at(), self.shop.head())

    def test_a_mates_commit_that_names_the_story_still_holds_the_push_when_it_broke_trunk(self):
        self.works_a_story()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n", saying="[ABC12345] refunds")
        self.shop.git("fetch", "-q")
        now = self.shop.trunk_is_at()
        self.shop.trunk_is("red", broken_by=now)

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), now)
        self.assertTrue(self.shop.said("Trunk is red"), self.shop.output)

    def test_a_trunk_that_turned_red_while_the_suite_ran_holds_the_push(self):
        self.works_a_story()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        now = self.shop.trunk_is_at()
        self.shop.trunk_will_turn_red_while_the_suite_runs()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), now)
        self.assertTrue(self.shop.said("Trunk is red"), self.shop.output)

    def test_a_red_trunk_holds_the_push_before_the_suite_runs_for_nothing(self):
        self.works_a_story()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.trunk_is("red", broken_by=self.shop.trunk_is_at())
        ran = self.shop.suite_runs()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.suite_runs(), ran)

    def test_a_push_goes_nowhere_when_the_suite_changed_where_the_branch_is_pushed(self):
        for changes in ("git config branch.master.merge refs/heads/elsewhere", "git config remote.origin.pushurl ../elsewhere.git"):
            with self.subTest(changes):
                self.setUp()
                self.works_a_story()
                self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
                now = self.shop.trunk_is_at()
                self.shop.while_the_suite_runs(changes)

                self.assertNotEqual(self.shop.push(), 0)

                self.assertEqual(self.shop.trunk_is_at(), now)
                self.assertTrue(self.shop.said("where the branch is pushed"), self.shop.output)

    def test_a_commit_the_suite_made_is_not_pushed(self):
        self.works_a_story()
        was = self.shop.head()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        now = self.shop.trunk_is_at()
        self.shop.while_the_suite_runs("git commit -q --no-verify --allow-empty -m '[ABC12345] slipped in'")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), now)
        self.assertEqual(self.shop.head(), was)
        self.assertTrue(self.shop.said("made a commit"), self.shop.output)

    def test_a_trunk_still_building_holds_the_push(self):
        self.works_a_story()
        self.shop.trunk_is("building")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("building"), self.shop.output)

    def test_a_repo_mainline_does_not_watch_is_pushed_to(self):
        self.works_a_story()
        self.shop.trunk_is("unwatched")

        self.assertEqual(self.shop.push(), 0, self.shop.output)

    def test_nothing_is_pushed_while_mainline_does_not_answer(self):
        self.works_a_story()
        self.shop.mainline_is_not_there()

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("Mainline hasn't said how trunk is"), self.shop.output)

    def test_a_pass_mainline_no_longer_takes_says_how_to_get_a_new_one(self):
        self.works_a_story()
        self.shop.mainline_will_answer(401, error="unauthorized")

        self.assertNotEqual(self.shop.push(), 0)

        self.assertEqual(self.shop.trunk_is_at(), self.before)
        self.assertTrue(self.shop.said("mainline-cycle status JOB"), self.shop.output)


if __name__ == "__main__":
    unittest.main()

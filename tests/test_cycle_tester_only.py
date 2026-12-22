"""Mainline story A19FE3FD, "Only the tester can change acceptance tests and
the DSL": while a story is worked, git refuses a commit that changes the
tester's paths unless it is the tester's own work, as its run left it.
People's commits outside a story are left alone, and the repo's own hooks
still run."""

import unittest

from drivers.shop import Shop


class OnlyTheTesterChangesTheTests(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_a_commit_that_changes_the_tests_is_rejected_and_names_the_file(self):
        self.shop.start()

        self.assertNotEqual(self.shop.commits_by_hand("loosen the check", {"checks/cash.sh": "true\n"}), 0)
        self.assertTrue(self.shop.said("checks/cash.sh"))
        self.assertEqual(self.shop.commits(), [])

    def test_a_commit_of_the_code_alone_is_taken(self):
        self.shop.start()

        self.assertEqual(self.shop.commits_by_hand("take coins", {"engine/pay.txt": "takes cash and coins\n"}), 0)

    def test_a_label_alone_isnt_enough(self):
        self.shop.start()
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()

        self.assertIsNotNone(run)
        self.assertNotEqual(self.shop.commits_by_hand("test cards", {"checks/cards.sh": "true\n"},
                                                      trailer=f"Mainline-Tester-Run: {run}"), 0)
        self.assertTrue(self.shop.said("checks/cards.sh"))

    def test_a_label_naming_no_run_isnt_enough(self):
        self.shop.start()

        self.assertNotEqual(self.shop.commits_by_hand("test coins", {"checks/coins.sh": "true\n"},
                                                      trailer="Mainline-Tester-Run: made-up"), 0)

    def test_the_testers_own_work_passes(self):
        self.shop.start()
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()

        self.assertEqual(self.shop.commits_by_hand("test cards", {}, trailer=f"Mainline-Tester-Run: {run}"), 0)
        self.assertEqual(self.shop.git("show", "--name-only", "--format=").split(), ["checks/cards.sh"])

    def test_the_cycle_commits_the_testers_work_on_its_own(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.agent_adds("cards")
        self.shop.built()

        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        tests, code = self.shop.all_commits()
        self.assertEqual(self.shop.git("show", "--name-only", "--format=", tests).split(), ["checks/cards.sh"])
        self.assertIn(f"Mainline-Tester-Run: {run}", self.shop.git("show", "-s", "--format=%B", tests))
        self.assertEqual(self.shop.git("show", "--name-only", "--format=", code).split(), ["engine/pay.txt"])

    def test_people_are_left_alone_when_no_story_is_worked(self):
        self.assertEqual(self.shop.commits_by_hand("loosen the check", {"checks/cash.sh": "true\n"}), 0)

        self.shop.start()
        self.shop.stop()

        self.assertEqual(self.shop.commits_by_hand("tighten it", {"checks/cash.sh": "grep -q cash engine/pay.txt\n"}),
                         0)

    def test_the_repos_own_hooks_still_run(self):
        self.shop.has_hooks_of_its_own()
        self.shop.start()

        self.assertEqual(self.shop.commits_by_hand("take coins", {"engine/pay.txt": "takes cash and coins\n"}), 0)
        self.assertEqual(self.shop.hooks_ran(), ["pre-commit", "commit-msg"])

    def test_stopping_puts_the_repos_hooks_back(self):
        self.shop.has_hooks_of_its_own()
        self.shop.start()
        self.shop.stop()

        self.assertEqual(self.shop.hooks_path(), "hooks")

    def test_stopping_leaves_no_hooks_where_there_were_none(self):
        self.shop.start()
        self.shop.stop()

        self.assertIsNone(self.shop.hooks_path())


if __name__ == "__main__":
    unittest.main()

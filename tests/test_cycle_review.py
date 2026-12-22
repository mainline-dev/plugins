"""Mainline story E69F117C, scenario "The whole story is reviewed and tidied":
the developer sees what the reviewer and the refactorer found, and only the
refactorings they pick are made."""

import unittest

from drivers.shop import Shop


class TheWholeStoryIsReviewedAndTidied(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, migrations=["migrate"])
        self.shop.scenario_is_committed("cards")

    def suggested(self, *names):
        self.shop.refactorer_will_suggest(*names)
        self.assertEqual(self.shop.suggest(), 0)

    def test_what_both_found_is_shown(self):
        self.shop.reviewer_will_leave("Refunds are not covered")
        self.assertEqual(self.shop.review(), 0)
        self.assertTrue(self.shop.said("Refunds are not covered"))

        self.suggested("Extract Function", "Rename Variable")
        self.assertTrue(self.shop.said("1. Extract Function"))
        self.assertTrue(self.shop.said("2. Rename Variable"))
        self.assertEqual(len(self.shop.all_commits()), 2)

    def test_only_the_refactoring_picked_is_made(self):
        self.suggested("Extract Function", "Rename Variable")
        self.shop.refactorer_will("printf 'takes cash, takes cards\\n' > engine/pay.txt")

        self.assertEqual(self.shop.tidy(2), 0)
        self.assertEqual(self.shop.commit("rename variable"), 0)

        self.assertIn('"Rename Variable"', self.shop.runs("refactorer")[1]["note"])
        self.assertNotIn("Extract Function", self.shop.runs("refactorer")[1]["note"])
        self.assertEqual(len(self.shop.runs("refactorer")), 2)
        self.assertEqual(self.shop.commits()[-1], "[ABC12345] rename variable")

    def test_one_that_was_not_suggested_is_not_made(self):
        self.assertNotEqual(self.shop.tidy(1), 0)
        self.suggested("Extract Function")

        for number in (0, 2, -1):
            self.assertNotEqual(self.shop.tidy(number), 0, number)
        self.assertEqual(len(self.shop.runs("refactorer")), 1)

    def test_the_same_one_is_not_made_twice(self):
        self.suggested("Extract Function")
        self.shop.refactorer_will("printf 'takes cash, takes cards\\n' > engine/pay.txt")
        self.shop.tidy(1)
        self.shop.commit("extract function")

        self.assertNotEqual(self.shop.tidy(1), 0)
        self.assertEqual(len(self.shop.runs("refactorer")), 2)

    def test_a_refactoring_that_breaks_the_suite_is_taken_back(self):
        self.suggested("Extract Function")
        self.shop.refactorer_will("echo nothing > engine/pay.txt")

        self.assertNotEqual(self.shop.tidy(1), 0)
        self.assertEqual(self.shop.changed(), [])
        self.assertNotEqual(self.shop.commit(), 0)

    def test_a_refactoring_the_refactorer_gave_up_on_is_taken_back(self):
        self.suggested("Extract Function")
        self.shop.refactorer_will("echo 'half done' >> engine/pay.txt", done=False)

        self.assertNotEqual(self.shop.tidy(1), 0)
        self.assertTrue(self.shop.said("Said by the refactorer"))
        self.assertEqual(self.shop.changed(), [])

    def test_a_refactoring_that_writes_a_migration_is_taken_back(self):
        self.suggested("Extract Function")
        runs = self.shop.suite_runs()
        self.shop.refactorer_will("mkdir -p migrate; echo 'drop table orders' > migrate/1.sql")

        self.assertNotEqual(self.shop.tidy(1), 0)
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertEqual(self.shop.changed(), [])

    def test_neither_starts_while_a_scenario_is_unfinished(self):
        self.shop.scenario_is_red("invoices", "Pay by invoice")

        self.assertNotEqual(self.shop.review(), 0)
        self.assertNotEqual(self.shop.suggest(), 0)
        self.assertEqual(self.shop.runs("reviewer") + self.shop.runs("refactorer"), [])

    def test_neither_starts_on_part_of_the_story(self):
        self.shop.scenario_is_committed("invoices")
        first = self.shop.all_commits()[:1]

        self.assertNotEqual(self.shop.review(first), 0)
        self.assertNotEqual(self.shop.suggest(first), 0)
        self.assertEqual(self.shop.runs("reviewer") + self.shop.runs("refactorer"), [])

    def test_a_job_to_suggest_is_not_a_job_to_change(self):
        self.suggested("Extract Function")

        self.assertNotEqual(self.shop.tidy(1, step="suggest"), 0)
        self.assertEqual(len(self.shop.runs("refactorer")), 1)


if __name__ == "__main__":
    unittest.main()

"""Mainline story E69F117C, scenario "I see a migration before it runs": the
developer is shown a new migration, and it runs only once they agree. Running
the suite is what runs it, so the suite waits."""

import unittest

from drivers.shop import Shop

MIGRATION = "migrate/001_cards.sql"


class ISeeAMigrationBeforeItRuns(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, migrations=["migrate"])
        self.shop.scenario_is_red("cards")
        self.before = self.shop.suite_runs()

    def agent_writes_a_migration(self, text="create table cards", takes="cards"):
        self.shop.write(MIGRATION, text + "\n")
        self.shop.agent_adds(takes)

    def test_a_migration_is_shown_before_it_runs(self):
        self.agent_writes_a_migration()

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said(MIGRATION))
        self.assertTrue(self.shop.said("create table cards"))
        self.assertEqual(self.shop.suite_runs(), self.before)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_it_runs_once_the_developer_agrees(self):
        self.agent_writes_a_migration()
        self.shop.built()

        self.assertEqual(self.shop.agree(), 0)
        self.assertEqual(self.shop.suite_runs(), self.before + 1)
        self.assertEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.git("show", f"HEAD:{MIGRATION}"), "create table cards\n")
        self.assertEqual(self.shop.runs("builder"), [])

    def test_only_the_migration_that_was_shown_is_agreed_to(self):
        self.agent_writes_a_migration()
        self.shop.built()
        self.shop.write(MIGRATION, "drop table orders\n")

        self.assertNotEqual(self.shop.agree(), 0)
        self.assertEqual(self.shop.suite_runs(), self.before)

    def test_a_migration_changed_on_a_later_try_is_shown_again(self):
        self.agent_writes_a_migration(takes="coins")
        self.shop.built()
        self.assertNotEqual(self.shop.agree(), 0)
        ran = self.shop.suite_runs()
        self.agent_writes_a_migration(text="create table payments")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("create table payments"))
        self.assertEqual(self.shop.suite_runs(), ran)
        self.assertEqual(self.shop.agree(), 0)

    def test_one_agreed_to_already_is_not_asked_about_again(self):
        self.agent_writes_a_migration(takes="coins")
        self.shop.built()
        self.shop.agree()
        self.shop.agent_adds("cards")

        self.assertEqual(self.shop.built(), 0)

    def test_the_agent_can_revise_it_before_agreement(self):
        self.agent_writes_a_migration()
        self.shop.built()
        self.agent_writes_a_migration(text="create table payments")

        self.assertNotEqual(self.shop.built(), 0)

        self.assertEqual(self.shop.suite_runs(), self.before)
        self.assertTrue(self.shop.said("create table payments"))

    def test_there_is_nothing_to_agree_to_without_one(self):
        self.assertNotEqual(self.shop.agree(), 0)
        self.assertEqual(self.shop.suite_runs(), self.before)


if __name__ == "__main__":
    unittest.main()

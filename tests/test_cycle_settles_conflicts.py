"""Mainline story 022C5CEC: trunk changed what a finished story changes too.
The cycle settles what it safely can, and asks the developer once about the
rest."""

import unittest

from drivers.shop import Shop

HELPER = "checks/wiring/till.txt"


class AFinishedStory(unittest.TestCase):
    """A story on the default play, whose one scenario is committed: it
    changed the app's code and a helper of the tests."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.developer_commits(HELPER, "opens with a key\n")
        self.shop.follows_a_trunk()
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.shop.writes_a_test_for("cards")
        self.shop.write(HELPER, "opens with a card\n")
        self.assertEqual(self.shop.sees_its_test_fail(), 0, self.shop.output)
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.was = self.shop.head()
        self.ran = len(self.shop.order())

    def another_scenario_is_committed(self, word):
        """Once its test is written."""
        self.assertEqual(self.shop.sees_its_test_fail(f"Pay by {word}"), 0, self.shop.output)
        self.shop.agent_adds(word)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(f"take {word}"), 0, self.shop.output)


class AConflictInATestHelperSettlesItself(AFinishedStory):
    def test_a_conflict_in_a_test_helper_settles_itself(self):
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds(HELPER), "opens with a code\n")
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cards\n")
        self.assertEqual(self.shop.order()[self.ran:], ["suite"])
        self.assertEqual(self.shop.asked(), [])
        self.assertEqual(self.shop.changed(), [])

    def test_lines_of_the_helper_only_the_story_changed_are_kept_too(self):
        lines = [f"till {number}\n" for number in range(9)]
        self.shop.writes_a_test_for("coins")
        self.shop.write("checks/wiring/tills.txt", "".join(lines))
        self.another_scenario_is_committed("coins")
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)
        self.shop.writes_a_test_for("notes")
        self.shop.write("checks/wiring/tills.txt", "".join(["the story's first\n", *lines[1:8], "the story's last\n"]))
        self.another_scenario_is_committed("notes")
        self.shop.trunk_moves("checks/wiring/tills.txt", "".join(["trunk's first\n", *lines[1:]]))

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds("checks/wiring/tills.txt"),
                         "".join(["trunk's first\n", *lines[1:8], "the story's last\n"]))

    def test_a_helper_trunk_took_away_stays_away(self):
        self.shop.trunk_takes_away(HELPER)

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertIsNone(self.shop.holds(HELPER))
        self.assertEqual(self.shop.changed(), [])

    def test_a_commit_trunks_version_leaves_empty_is_no_longer_the_storys(self):
        self.shop.refactorer_will_suggest("Name the till")
        self.assertEqual(self.shop.suggest(), 0, self.shop.output)
        self.assertEqual(self.shop.tidies(1), 0, self.shop.output)
        self.shop.write(HELPER, "opens with a named card\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("name the till"), 0, self.shop.output)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        left = self.shop.commits_not_on_trunk()
        self.assertEqual(list(left.values()), ["[ABC12345] take cards", "[ABC12345] take coins"])
        self.assertEqual(self.shop.review(commits=list(left)), 0, self.shop.output)

    def test_a_team_that_has_the_cycle_mend_nothing_is_asked(self):
        self.shop.team_lets_the_cycle_try(0)
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")
        was = self.shop.head()
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(len(self.shop.asked()), 1)
        self.assertEqual(self.shop.head(), was)


if __name__ == "__main__":
    unittest.main()

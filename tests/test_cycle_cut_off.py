"""Mainline story F4C39E8D, "A cycle that was cut off carries on where it
stopped": a step that was killed part way is finished when it is run again,
and nothing it had already done is done twice."""

import unittest

from drivers.shop import Shop


class ACycleThatWasCutOff(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        assert self.shop.sees_its_test_fail() == 0, self.shop.output
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output

    # A step cut off part way is finished.

    def test_a_commit_cut_off_once_git_took_it_is_finished_when_run_again(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(len(self.shop.commits()), 1)
        self.shop.writes_a_test_for("invoices")
        self.assertEqual(self.shop.sees_its_test_fail("Pay by invoice"), 0, self.shop.output)

    def test_until_the_step_is_run_again_no_other_step_is_taken(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()

        self.assertNotEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"commit", "abandon"})
        self.assertEqual(self.shop.where(), 0, self.shop.output)
        self.assertEqual(self.shop.steps_it_can_take(), {"commit", "abandon"})

    def test_the_developer_can_give_up_a_story_whose_step_was_cut_off(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()

        self.assertEqual(self.shop.gives_up(), 0, self.shop.output)
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.assertEqual(self.shop.steps_it_can_take(), set())
        self.assertEqual(self.shop.where(), 0, self.shop.output)
        self.assertNotIn("commit", self.shop.steps_it_can_take())


class ACommitOfATestersRunsThatWasCutOff(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output

    def test_each_commit_is_made_once_when_the_cycle_was_cut_off_between_them(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        tests, code = self.shop.commits_made()
        self.assertEqual(self.shop.files_in(tests), ["checks/cards.sh"])
        self.assertEqual(self.shop.files_in(code), ["engine/pay.txt"])
        self.assertEqual(self.shop.changed(), [])

    def test_a_commit_somebody_else_made_meanwhile_is_not_taken_for_the_cycles(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()
        self.shop.developer_commits("engine/notes.txt", "a note\n")
        made = self.shop.commits_made()

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits_made(), made)


class ARebaseThatWasCutOff(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")

    def test_it_is_made_again_from_the_commits_as_they_were(self):
        self.shop.next_rebase_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.assertEqual("refunds cash\n", self.shop.holds("engine/refunds.txt"))
        self.assertEqual(self.shop.review(), 0, self.shop.output)
        self.shop.tester_will_test_for("coins")
        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)


if __name__ == "__main__":
    unittest.main()

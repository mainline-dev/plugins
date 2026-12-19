"""Trunk moves on while a story is worked. Between scenarios, the cycle
rebases the story's commits onto it and carries on from them."""

import unittest

from cycle_dsl import Shop


class TrunkMovesOn(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.follows_a_trunk()
        self.shop.start()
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

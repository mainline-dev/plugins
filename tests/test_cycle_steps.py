"""Mainline story 81CC44CA, "My agent's cycle takes only the steps its play
allows, and tells me where it is": the cycle keeps one table of the steps
that can be taken from each step it can be on. A step taken out of order is
refused, and the refusal names the steps that can be taken instead."""

import unittest

from drivers.shop import Shop


class TheCycleTakesOnlyTheStepsItsTableAllows(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")

    def test_a_step_out_of_order_is_refused(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        made = self.shop.commits_made()

        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commits_made(), made)
        self.assertEqual(self.shop.steps_it_can_take(), {"green", "red", "drop", "stop"})

    def test_where_the_story_is(self):
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.scenario_is_red("cheques", "Pay by cheque")

        self.assertEqual(self.shop.where(), 0, self.shop.output)

        self.assertEqual(self.shop.step_it_is_on(), "red")
        self.assertEqual(self.shop.still_owed(), ["scenario", "push"])


if __name__ == "__main__":
    unittest.main()

"""Mainline story E69F117C, scenario "A builder that can't get to green stops":
after the third try nothing is committed, and the developer is asked."""

import unittest

from drivers.shop import Shop


class ABuilderThatCantGetToGreenStops(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.start()
        self.shop.scenario_is_red("cards")

    def builder_fails(self, times):
        for _ in range(times):
            self.shop.builder_will_add("coins")
            self.assertNotEqual(self.shop.green(), 0)

    def test_the_developer_is_asked_after_the_third_try(self):
        self.builder_fails(2)
        self.assertFalse(self.shop.said("Ask the developer"))

        self.builder_fails(1)

        self.assertTrue(self.shop.said("the till refused cards"))
        self.assertTrue(self.shop.said("Ask the developer"))
        self.assertEqual(self.shop.commits(), [])

    def test_there_is_no_fourth_try(self):
        self.builder_fails(3)
        self.shop.builder_will_add("cards")

        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(len(self.shop.runs("builder")), 3)

    def test_a_new_test_gives_the_builder_no_more_tries(self):
        self.builder_fails(3)
        self.shop.tester_will_test_for("cards")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_a_run_that_failed_is_a_try(self):
        for _ in range(3):
            self.shop.builder_will("exit 1")
            self.shop.green()

        self.assertTrue(self.shop.said("Ask the developer"))
        self.shop.green()
        self.assertEqual(len(self.shop.runs("builder")), 3)

    def test_the_third_try_can_still_pass(self):
        self.builder_fails(2)
        self.shop.builder_will_add("cards")

        self.assertEqual(self.shop.green(), 0)

    def test_the_developer_can_give_three_more(self):
        self.builder_fails(3)
        self.assertEqual(self.shop.again(), 0)
        self.builder_fails(2)
        self.assertFalse(self.shop.said("Ask the developer"))
        self.builder_fails(1)

        self.assertTrue(self.shop.said("Ask the developer"))

    def test_the_developer_can_throw_the_scenario_away(self):
        self.builder_fails(3)

        self.assertEqual(self.shop.drop(), 0)
        self.assertEqual(self.shop.changed(), [])
        self.shop.scenario_is_red("cards")
        self.shop.builder_will_add("cards")
        self.assertEqual(self.shop.green(), 0)

    def test_the_developer_can_take_over(self):
        self.builder_fails(3)

        self.assertEqual(self.shop.stop(), 0)
        self.assertEqual(self.shop.changed(), ["checks/cards.sh", "engine/pay.txt"])
        self.assertNotEqual(self.shop.green(), 0)
        self.assertTrue(self.shop.said("No story"))

    def test_the_next_scenario_has_three_tries_of_its_own(self):
        self.builder_fails(2)
        self.shop.builder_will_add("cards")
        self.shop.green()
        self.shop.commit()
        self.shop.scenario_is_red("invoices", "Pay by invoice")

        for _ in range(2):
            self.shop.builder_will_add("coins")
            self.shop.green("Pay by invoice")

        self.assertFalse(self.shop.said("Ask the developer"))

    def test_a_change_made_by_the_developer_can_be_kept_by_stopping(self):
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.stop(), 0)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash and cards\n")


if __name__ == "__main__":
    unittest.main()

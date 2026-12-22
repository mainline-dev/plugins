"""What failed is read from the test runner's summary, or from its JUnit
report, wherever in the suite's output it is."""

import unittest

from drivers.shop import Shop


class WhatFailed(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_a_failure_far_up_the_output_is_shown_to_the_agent(self):
        for runner in ("minitest", "junit"):
            with self.subTest(runner):
                shop = Shop()
                self.addCleanup(shop.close)
                shop.suite_is_loud(runner)
                shop.start(reports=runner == "junit")
                shop.scenario_is_red("cards")

                self.assertTrue(shop.said("the till refused cards"))
                self.assertTrue(shop.said("checks/cards.sh"))
                self.assertFalse(shop.said("worker 2 passed"))

    def test_the_agent_sees_what_its_own_change_broke(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("checks/cash.sh"))
        self.assertFalse(self.shop.said("the till refused cards"))

    def test_every_failure_is_given(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.tester_will_write("checks/cards.sh", "echo 'the till refused cards'; exit 1")
        self.shop.red()
        self.shop.write("engine/pay.txt", "takes nothing\n")

        self.shop.built()

        self.assertTrue(self.shop.said("the till refused cards"))
        self.assertTrue(self.shop.said("checks/cash.sh"))

    def test_an_old_report_is_not_read(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.suite_stops_reporting()
        self.shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertFalse(self.shop.said("the till refused cards"))
        self.assertTrue(self.shop.said("worker 2 passed test 399"))

    def test_a_suite_that_says_it_another_way_is_shown_from_its_end(self):
        self.shop.start()
        self.shop.scenario_is_red("cards")

        self.assertTrue(self.shop.said("FAILED checks/cards.sh"))


if __name__ == "__main__":
    unittest.main()

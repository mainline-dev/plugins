"""New work can break an older acceptance test. Then one of the two is wrong,
or the build is, and only the developer can say which. The cycle stops,
shows the older test beside the scenario, and asks."""

import unittest

from cycle_dsl import Shop


class AnOlderTestBreaks(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def test_the_cycle_stops_at_the_conflict_and_shows_the_older_test_beside_the_scenario(self):
        self.shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Till cash"), self.shop.output)
        self.assertTrue(self.shop.said("Scenario: Pay by card"), self.shop.output)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_the_builders_change_stops_there_too(self):
        self.shop.builder_will_write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(self.shop.green(), 0)
        self.assertTrue(self.shop.said("Till cash"), self.shop.output)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)

    def test_until_the_developer_answers_green_asks_again_and_nothing_is_edited(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)
        self.assertNotEqual(self.shop.edits("engine/pay.txt"), None)

    def test_only_the_scenarios_own_test_failing_is_no_conflict(self):
        self.shop.write("engine/pay.txt", "takes cash\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertFalse(self.shop.said("which is wrong"), self.shop.output)
        self.assertTrue(self.shop.said("The suite still fails"), self.shop.output)


if __name__ == "__main__":
    unittest.main()

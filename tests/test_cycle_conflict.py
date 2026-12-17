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



class TheBuildIsWrong(unittest.TestCase):
    """The developer says the older test and the scenario are both right, so
    the build has to change."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def test_the_builder_tries_again_with_the_failure(self):
        self.shop.builder_will_write("engine/pay.txt", "takes cards\n")
        self.shop.green()

        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)
        self.shop.builder_will_write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.green(), 0, self.shop.output)
        self.assertIn("Till cash", self.shop.runs("builder")[-1]["note"])
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_that_try_is_one_of_its_three(self):
        for _ in range(3):
            self.shop.builder_will_write("engine/pay.txt", "takes cards\n")
            self.assertNotEqual(self.shop.green(), 0)
            self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)

        self.assertNotEqual(self.shop.green(), 0)
        self.assertTrue(self.shop.said("three tries"), self.shop.output)
        self.assertEqual(len(self.shop.runs("builder")), 3)

    def test_the_main_agent_builds_again_when_it_built(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()

        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)
        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_only_the_developer_gives_the_answer(self):
        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle wrong build"), "ask")

    def test_there_is_nothing_to_answer_without_a_conflict(self):
        self.assertNotEqual(self.shop.says_wrong("build"), 0)


if __name__ == "__main__":
    unittest.main()

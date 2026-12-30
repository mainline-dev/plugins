"""When the coding agent is stuck it keeps the failing test. The developer
can still drop the work, or give the story up and take over."""

import unittest

from drivers.shop import Shop


class WhenTheCodingAgentIsStuck(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def agent_fails(self, times):
        for _ in range(times):
            self.shop.agent_adds("coins")
            self.assertNotEqual(self.shop.built(), 0)
            self.assertIn("the till refused cards", self.shop.output)
            self.assertNotIn("builder", self.shop.output)
            self.assertEqual(self.shop.commits(), [])

    def test_failed_builds_never_launch_a_specialist(self):
        self.agent_fails(3)
        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertIsNone(self.shop.edits("engine/pay.txt"))

    def test_the_agent_can_correct_the_code_without_a_paid_retry(self):
        self.agent_fails(3)
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_the_developer_can_throw_the_scenario_away(self):
        self.agent_fails(3)

        self.assertEqual(self.shop.drop(), 0)
        self.assertEqual(self.shop.changed(), [])
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0)

    def test_the_developer_can_take_over(self):
        self.agent_fails(3)

        self.assertNotEqual(self.shop.stop(), 0)
        self.assertEqual(self.shop.gives_up(), 0)
        self.assertEqual(self.shop.changed(), ["checks/cards.sh", "engine/pay.txt"])
        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("No story"))

    def test_next_scenario_also_stays_with_the_agent(self):
        self.agent_fails(2)
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.commit(), 0)
        self.shop.scenario_is_red("invoices", "Pay by invoice")
        self.assertNotEqual(self.shop.green("Pay by invoice"), 0)
        self.assertEqual(self.shop.runs("builder"), [])
        self.shop.agent_adds("invoices")
        self.assertEqual(self.shop.built(), 0)

    def test_a_change_made_by_the_developer_can_be_kept_by_giving_the_story_up(self):
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.gives_up(), 0)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash and cards\n")


if __name__ == "__main__":
    unittest.main()

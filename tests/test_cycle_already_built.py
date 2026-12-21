"""The tester's new test can pass already, because an earlier scenario's work
built this one too. The cycle keeps it and waits, and the developer answers.
When they say the scenario is already built, Mainline is told, and the test
is committed as the scenario's test."""

import unittest

from drivers.shop import Shop


class TheScenarioIsAlreadyBuilt(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.start()
        # The shop already takes cash, so this test passes.
        self.shop.tester_will_write("checks/card.sh", "grep -q cash engine/pay.txt\n")
        self.shop.red()

    def test_mainline_is_told_then_the_test_is_committed(self):
        self.shop.mainline_will_answer(201, said="recorded", work="keep")

        self.assertEqual(self.shop.says_already_built(), 0, self.shop.output)
        sent = self.shop.sent_to_mainline()
        self.assertEqual("https://mainline.dev/api/already-built", sent["url"])
        self.assertIn("Authorization: Bearer pass-for-one-run.signed", sent["headers"])
        self.assertFalse(sent["pass_on_command_line"])
        self.assertEqual(self.shop.changed(), [])
        self.assertEqual(self.shop.files_in("HEAD"), ["checks/card.sh"])
        self.assertIn("Mainline-Tester-Run:", self.shop.commits()[-1])

    def test_mainline_having_it_already_still_commits_the_test(self):
        self.shop.mainline_will_answer(409, said="used", work="keep")

        self.assertEqual(self.shop.says_already_built(), 0, self.shop.output)
        self.assertEqual(self.shop.files_in("HEAD"), ["checks/card.sh"])

    def test_nothing_is_committed_when_mainline_refuses_it(self):
        self.shop.mainline_will_answer(409, said="not_passing", work="keep")

        self.assertNotEqual(self.shop.says_already_built(), 0)
        self.assertEqual(self.shop.commits(), [])
        self.assertEqual(self.shop.changed(), ["checks/card.sh"])

    def test_nothing_is_committed_when_mainline_is_not_there(self):
        self.shop.mainline_is_not_there()

        self.assertNotEqual(self.shop.says_already_built(), 0)
        self.assertEqual(self.shop.commits(), [])

    def test_the_next_scenario_starts_from_the_committed_test(self):
        self.shop.mainline_will_answer(201, said="recorded", work="keep")
        self.shop.says_already_built()
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red("Pay by cards"), 0, self.shop.output)
        self.assertEqual(self.shop.changed(), ["checks/cards.sh"])


class NothingIsWaiting(unittest.TestCase):
    def test_the_developer_cant_say_built_before_a_test_passes(self):
        shop = Shop()
        self.addCleanup(shop.close)
        shop.start()
        shop.mainline_will_answer(201, said="recorded", work="keep")

        self.assertNotEqual(shop.says_already_built(), 0)
        self.assertFalse(shop.sent_to_mainline()["sent"])


if __name__ == "__main__":
    unittest.main()

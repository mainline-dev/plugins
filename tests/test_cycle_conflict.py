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



class TheReportNamesNoFileOrTheWrongOne(unittest.TestCase):
    """A report's word for which file a test is in can't be relied on, so the
    older test is found by its own name in the tester's files."""

    def conflict(self, reported_file):
        shop = Shop()
        self.addCleanup(shop.close)
        shop.write("checks/cash.sh", "# cash\ngrep -q cash engine/pay.txt\n")
        shop.git("commit", "-q", "-a", "-m", "named")
        shop.suite_is_loud("junit")
        shop.suite_names_the_file_of_each_test(as_=reported_file)
        shop.start(reports=True)
        shop.scenario_is_red("cards")
        shop.write("engine/pay.txt", "takes cards\n")
        self.assertNotEqual(shop.built(), 0)
        return shop

    def test_the_file_that_holds_the_test_is_shown_when_the_report_names_another(self):
        shop = self.conflict("checks/helpers.sh")

        self.assertTrue(shop.said("Till cash [checks/cash.sh]"), shop.output)

    def test_the_cycle_still_stops_when_the_report_names_no_file(self):
        shop = self.conflict(None)

        self.assertTrue(shop.said("Till cash [checks/cash.sh]"), shop.output)
        self.assertTrue(shop.said("which is wrong"), shop.output)

    def test_a_unit_test_that_fails_is_no_conflict_though_an_acceptance_test_says_its_name(self):
        shop = Shop()
        self.addCleanup(shop.close)
        shop.write("checks/cash.sh", "# cash\ngrep -q cash engine/pay.txt\n")
        shop.write("engine/units.txt", "cash\n")
        shop.git("add", "-A")
        shop.git("commit", "-q", "-m", "a unit test")
        shop.suite_is_loud("junit")
        shop.suite_names_the_file_of_each_test(as_="engine/units.txt")
        shop.start(reports=True)
        shop.scenario_is_red("cards")
        shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(shop.built(), 0)
        self.assertFalse(shop.said("which is wrong"), shop.output)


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



class TheScenarioIsWrong(unittest.TestCase):
    """The developer says the older test is right and the scenario isn't.
    The cycle tells Mainline itself, and drops the work only once Mainline
    has taken it."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def conflict(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()

    def test_mainline_is_told_naming_the_test_then_the_work_is_dropped(self):
        self.conflict()
        self.shop.mainline_will_answer(201, said="recorded", work="drop")

        self.assertEqual(self.shop.says_wrong("scenario"), 0, self.shop.output)
        sent = self.shop.sent_to_mainline()
        self.assertEqual("https://mainline.dev/api/wrong-scenarios", sent["url"])
        self.assertEqual({"tests": ["checks/cash.sh: cash"]}, sent["body"])
        self.assertIn("Authorization: Bearer pass-for-one-run.signed", sent["headers"])
        self.assertFalse(sent["pass_on_command_line"])
        self.assertEqual("takes cash\n", self.shop.holds("engine/pay.txt"))
        self.assertIsNone(self.shop.holds("checks/cards.sh"))
        self.assertTrue(self.shop.said("skip"), self.shop.output)

    def test_mainline_having_it_already_still_drops_the_work(self):
        self.conflict()
        self.shop.mainline_will_answer(409, said="used", work="drop")

        self.assertEqual(self.shop.says_wrong("scenario"), 0, self.shop.output)
        self.assertEqual("takes cash\n", self.shop.holds("engine/pay.txt"))

    def test_nothing_is_dropped_when_mainline_refuses_it(self):
        self.conflict()
        self.shop.mainline_will_answer(409, said="not_worked", work="keep")

        self.assertNotEqual(self.shop.says_wrong("scenario"), 0)
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))
        self.assertTrue(self.shop.said("409"), self.shop.output)
        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)

    def test_nothing_is_dropped_when_mainline_cant_be_reached(self):
        self.conflict()
        self.shop.mainline_is_not_there()

        self.assertNotEqual(self.shop.says_wrong("scenario"), 0)
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))

    def test_nothing_is_sent_to_an_address_that_isnt_mainlines(self):
        self.shop.job_records_elsewhere()
        self.shop.scenario_is_red("cards")
        self.conflict()
        self.shop.mainline_will_answer(201, said="recorded", work="drop")

        self.assertNotEqual(self.shop.says_wrong("scenario"), 0)
        self.assertFalse(self.shop.sent_to_mainline()["sent"])
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))

    def test_only_the_developer_gives_the_answer(self):
        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle wrong scenario"), "ask")
        self.assertTrue(self.shop.said("scenario"), self.shop.output)


if __name__ == "__main__":
    unittest.main()

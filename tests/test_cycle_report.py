"""Green is more than a suite that exits 0. The cycle saw the tester's test
fail, by its name in the suite's report, and green wants the report of this
run to show that same test ran and passed. So a change to what the suite runs
can't hide a test that still fails, or one that no longer runs."""

import unittest

from drivers.shop import Shop


class GreenReadsTheSuitesReport(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def test_the_testers_test_reported_as_passed_is_green(self):
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_a_suite_changed_to_leave_the_testers_test_out_is_not_green(self):
        self.shop.suite_is_changed(leaves_out="cards")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Till cards"))
        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.all_commits(), [])

    def test_a_suite_changed_to_skip_the_testers_test_is_not_green(self):
        self.shop.suite_is_changed(skips="cards")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Till cards"))
        self.assertNotEqual(self.shop.commit(), 0)

    def test_a_suite_that_passes_and_writes_no_report_is_not_green(self):
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.suite_stops_reporting()

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Till cards"))
        self.assertNotEqual(self.shop.commit(), 0)

    def test_the_code_can_still_be_put_right_after_green_was_refused(self):
        self.shop.suite_is_changed(leaves_out="cards")
        self.shop.built()

        self.assertIsNone(self.shop.edits("suite"))
        self.shop.git("checkout", "-q", "HEAD", "--", "suite")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_a_builder_job_cannot_change_the_suite(self):
        self.shop.builder_will_change_the_suite(leaves_out="cards")

        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertNotIn("suite", self.shop.changed())
        self.assertNotEqual(self.shop.commit(), 0)


class TheReportsCanBeAFolder(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports="folder")
        self.shop.scenario_is_red("cards")

    def test_the_reports_in_it_show_the_testers_test_passed(self):
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_the_last_runs_reports_in_it_are_never_read(self):
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.suite_stops_reporting()

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Till cards"))


class WithNoReportOfTheFailingTest(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_the_main_agent_is_told_at_red_that_green_needs_a_report(self):
        self.shop.start()
        self.shop.scenario_is_red("cards")

        self.assertTrue(self.shop.said("--reports"))

    def test_the_main_agents_build_cant_be_called_green(self):
        self.shop.start()
        self.shop.scenario_is_red("cards")
        runs = self.shop.suite_runs()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("--reports"))
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_a_builder_job_cannot_bypass_the_missing_report(self):
        self.shop.start()
        self.shop.scenario_is_red("cards")
        self.shop.builder_will_add("cards")
        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertNotEqual(self.shop.commit(), 0)


if __name__ == "__main__":
    unittest.main()

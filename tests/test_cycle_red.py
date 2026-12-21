"""Mainline story E69F117C, scenario "The builder starts from a failing test":
the tester's test is seen to fail before the builder starts.

  python3 -m unittest discover tests     run every test of the cycle"""

import unittest

from drivers.shop import Shop


class TheBuilderStartsFromAFailingTest(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_the_testers_test_is_seen_to_fail_before_the_builder_starts(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(), 0)
        self.assertTrue(self.shop.said("the till refused cards"))
        self.assertEqual(self.shop.runs("builder"), [])

        self.shop.builder_will_add("cards")
        self.shop.green()

        self.assertEqual(len(self.shop.runs("builder")), 1)

    def test_the_builder_is_given_the_failure(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")
        self.shop.red()
        self.shop.builder_will_add("cards")

        self.shop.green()

        self.assertIn("the till refused cards", self.shop.runs("builder")[0]["note"])

    def test_the_tester_is_given_its_job_and_nothing_else(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")

        self.shop.red()

        self.assertIsNone(self.shop.runs("tester")[0]["note"])

    def test_the_builder_does_not_start_before_the_tester(self):
        self.shop.start()

        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_the_builder_does_not_start_on_another_scenario(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")
        self.shop.red("Pay by card")

        self.assertNotEqual(self.shop.green("Pay by invoice"), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_a_test_that_already_passes_waits_for_the_developer(self):
        self.shop.start()
        self.shop.tester_will_test_for("cash")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertTrue(self.shop.said("already passes"))
        self.assertEqual(self.shop.changed(), ["checks/cash.sh"])
        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_the_tester_is_not_run_again_while_the_developer_is_asked(self):
        self.shop.start()
        self.shop.tester_will_test_for("cash")
        self.shop.red()
        self.shop.tester_will_test_for("cards")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)
        self.assertEqual(self.shop.changed(), ["checks/cash.sh"])

    def test_the_tester_can_be_run_again_from_a_clean_start(self):
        self.shop.start()
        self.shop.tester_will_write("checks/typo.sh", "gerp cards engine/pay.txt")
        self.shop.red()
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.changed(), ["checks/cards.sh"])

    def test_a_tester_that_writes_nothing_is_not_a_failing_test(self):
        self.shop.start()

        self.assertNotEqual(self.shop.red(), 0)
        self.assertTrue(self.shop.said("Said by the tester"))
        self.assertNotEqual(self.shop.green(), 0)

    def test_a_run_that_broke_its_job_is_taken_back(self):
        self.shop.start()
        self.shop.tester_will_break_its_job()

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\n")
        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_the_developers_own_files_stay_as_they_were(self):
        self.shop.write("my notes.txt", "half an idea")
        self.shop.start()
        self.shop.tester_will_test_for("cash")

        self.shop.red()

        self.assertEqual(self.shop.holds("my notes.txt"), "half an idea")
        self.assertEqual(self.shop.changed(), ['"my notes.txt"', "checks/cash.sh"])

    def test_a_change_no_specialist_made_stops_the_cycle(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")
        self.shop.red()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertNotEqual(self.shop.green(), 0)
        self.assertTrue(self.shop.said("engine/pay.txt"))
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash and cards\n")
        self.assertEqual(self.shop.runs("builder"), [])

    def test_a_commit_the_cycle_did_not_make_stops_it(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")
        self.shop.red()
        self.shop.git("commit", "-q", "--no-verify", "-m", "sneaked in")

        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_a_story_starts_only_from_a_suite_that_passes(self):
        self.shop.write("checks/broken.sh", "exit 1")
        self.shop.git("add", "-A")
        self.shop.git("commit", "-q", "-m", "a red trunk")

        self.assertNotEqual(self.shop.start(), 0)
        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.runs("tester"), [])

    def test_a_story_starts_only_with_everything_committed(self):
        self.shop.write("engine/pay.txt", "half written")

        self.assertNotEqual(self.shop.start(), 0)
        self.assertTrue(self.shop.said("not committed"))

    def test_a_second_story_waits_for_the_first(self):
        self.shop.start("ABC12345")

        self.assertNotEqual(self.shop.start("DEF67890"), 0)
        self.assertTrue(self.shop.said("ABC12345"))

    def test_a_job_for_another_story_is_refused(self):
        self.shop.start("ABC12345")

        self.assertNotEqual(self.shop.red(story="DEF67890"), 0)
        self.assertEqual(self.shop.runs("tester"), [])

    def test_each_step_takes_only_its_own_specialists_job(self):
        self.shop.start()

        self.assertNotEqual(self.shop.red(job_for="builder"), 0)
        self.assertEqual(self.shop.runs("builder"), [])

        self.shop.tester_will_test_for("cards")
        self.shop.red()

        self.assertNotEqual(self.shop.green(job_for="tester"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_it_works_from_a_folder_inside_the_checkout(self):
        self.shop.start()
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(inside="engine"), 0)


if __name__ == "__main__":
    unittest.main()

"""Mainline story 42538CFA: a tester whose test is broken is told why, and
corrects it, so nobody pays for a new one that may break the same way."""

import unittest

from drivers.shop import Shop

DOES_NOT_COMPILE = "if grep -q cards engine/pay.txt; then\n"


class TheTestDoesntCompile(unittest.TestCase):
    """Scenario: The test doesn't compile."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.tester_will_write("checks/cards.sh", DOES_NOT_COMPILE)
        self.shop.red()

    def test_the_main_agent_is_told_the_test_never_ran(self):
        self.assertNotEqual(self.shop.code, 0)
        self.assertTrue(self.shop.said("never ran"))

    def test_nothing_can_be_built_yet(self):
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertNotEqual(self.shop.built(), 0)
        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])

    def test_the_tester_gets_the_compilers_error_and_its_own_test_to_correct(self):
        self.shop.tester_will("grep -q if checks/cards.sh && echo ':; else exit 1; fi' >> checks/cards.sh")

        self.shop.red()

        self.assertIn("checks/cards.sh", self.shop.runs("tester")[1]["failure"])
        self.assertIn("else exit 1; fi", self.shop.holds("checks/cards.sh"))

    def test_the_corrected_test_is_built_for_and_committed_as_each_run_left_it(self):
        self.shop.tester_will_test_for("cards")
        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.assertEqual([self.shop.files_in(each) for each in self.shop.commits_made()],
                         [["checks/cards.sh"], ["checks/cards.sh"], ["engine/pay.txt"]])
        self.assertEqual([each.splitlines()[0] for each in self.shop.commits()],
                         ["[ABC12345] test for take cards", "[ABC12345] corrected test for take cards",
                          "[ABC12345] take cards"])

    def test_a_tester_on_another_scenario_starts_afresh(self):
        self.shop.tester_will_test_for("invoice")

        self.shop.red("Pay by invoice")

        self.assertIsNone(self.shop.runs("tester")[1]["failure"])
        self.assertEqual(self.shop.changed(), ["checks/invoice.sh"])


class TheTestFailsForTheWrongReason(unittest.TestCase):
    """Scenario: The test fails for the wrong reason."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.tester_will_write("checks/cards.sh", "gerp cards engine/pay.txt")
        assert self.shop.red() == 0, self.shop.output

    def test_the_tester_gets_that_failure_and_corrects_its_test(self):
        self.shop.tester_will("sed -i.was s/gerp/grep/ checks/cards.sh && rm checks/cards.sh.was")

        self.assertEqual(self.shop.sends_the_test_back(), 0, self.shop.output)
        self.assertIn("gerp", self.shop.runs("tester")[1]["failure"])
        self.assertEqual(self.shop.holds("checks/cards.sh"), "grep cards engine/pay.txt\n")

    def test_each_run_is_committed_as_it_left_the_tests(self):
        self.shop.tester_will("echo 'grep -q cards engine/pay.txt' > checks/cards.sh")
        self.shop.sends_the_test_back()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)

        self.assertEqual([self.shop.holds_at(each, "checks/cards.sh") for each in self.shop.commits_made()[:2]],
                         ["gerp cards engine/pay.txt\n", "grep -q cards engine/pay.txt\n"])

    def test_a_run_that_corrects_one_file_is_kept_as_changing_that_one(self):
        self.shop.tester_will("echo 'gerp cards engine/pay.txt' > checks/cards.sh; "
                              "echo 'grep -q cards engine/pay.txt' > checks/wallet.sh")
        self.shop.red()
        self.shop.tester_will("echo 'grep -q cards engine/pay.txt' > checks/cards.sh")
        self.shop.sends_the_test_back()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.built()

        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)

        self.assertEqual([self.shop.files_in(each) for each in self.shop.commits_made()],
                         [["checks/cards.sh", "checks/wallet.sh"], ["checks/cards.sh"], ["engine/pay.txt"]])

    def test_code_already_written_for_the_test_is_never_lost(self):
        self.shop.write("engine/pay.txt", "takes cash, and half of something\n")
        self.shop.built()

        self.assertNotEqual(self.shop.sends_the_test_back(), 0)

        self.assertEqual(len(self.shop.runs("tester")), 1)
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash, and half of something\n")
        self.assertTrue(self.shop.said("engine/pay.txt"))

    def test_there_must_be_a_failing_test_to_send_back(self):
        self.assertNotEqual(self.shop.sends_the_test_back("Pay by invoice"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_without_being_sent_back_it_is_still_thrown_away(self):
        self.shop.tester_will_test_for("invoice")

        self.shop.red()

        self.assertIsNone(self.shop.runs("tester")[1]["failure"])
        self.assertEqual(self.shop.changed(), ["checks/invoice.sh"])


if __name__ == "__main__":
    unittest.main()

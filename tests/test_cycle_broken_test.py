"""Mainline story 42538CFA: a tester whose test is broken is told why, and
corrects it, so nobody pays for a new one that may break the same way."""

import unittest

from cycle_dsl import Shop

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


if __name__ == "__main__":
    unittest.main()

"""Mainline story 618CB3FC, "My coding agent makes the refactorings I pick,
inside the cycle": once the refactorer has suggested refactorings and the
developer has picked, the main agent makes each one itself. The cycle lets it
change the code, with no refactorer's job to make the change."""

import unittest

from drivers.shop import Shop


class TheMainAgentMakesTheRefactoringsPicked(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)

    def suggested(self, *names):
        self.shop.refactorer_will_suggest(*names)
        self.assertEqual(self.shop.suggest(), 0, self.shop.output)

    # The coding agent makes a picked refactoring.

    def test_starting_one_lets_the_main_agent_change_the_code(self):
        self.suggested("Extract Function", "Rename Variable")
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")

        self.assertEqual(self.shop.tidies(2), 0, self.shop.output)

        self.assertTrue(self.shop.said("Rename Variable"))
        self.assertFalse(self.shop.said("Extract Function"))
        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.assertEqual(len(self.shop.runs("refactorer")), 1)

    def test_one_that_was_not_suggested_is_not_started(self):
        self.assertNotEqual(self.shop.tidies(1), 0)
        self.suggested("Extract Function")

        for number in (0, 2, -1):
            self.assertNotEqual(self.shop.tidies(number), 0, number)
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")

    def test_none_starts_while_a_scenario_is_unfinished(self):
        self.suggested("Extract Function")
        self.shop.scenario_is_red("invoices", "Pay by invoice")

        self.assertNotEqual(self.shop.tidies(1), 0)
        self.assertTrue(self.shop.said("Commit it first"))

    def test_a_second_one_waits_for_the_first(self):
        self.suggested("Extract Function", "Rename Variable")
        self.shop.tidies(1)

        self.assertNotEqual(self.shop.tidies(2), 0)
        self.assertTrue(self.shop.said("Commit it first"))


if __name__ == "__main__":
    unittest.main()

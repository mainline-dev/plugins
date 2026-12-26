"""Mainline story 7FB9D992, scenarios "A security problem is settled before
the push" and "An unfixed problem stays out of Mainline": what the security
specialist finds in the story's change is fixed before the push, or the
developer is asked. Until each problem is settled nothing is pushed. Only
those fixed are given to the main agent to record."""

import unittest

from drivers.shop import Shop

READ = "Anyone can read any receipt"
GUESS = "Order numbers can be guessed"


class ASecurityProblemIsSettledBeforeThePush(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100), migrations=["migrate"])
        self.shop.scenario_is_committed("cards")
        self.shop.follows_a_trunk()

    def found(self, *problems):
        self.shop.security_will_find(*problems)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)

    def fixed(self, number):
        self.assertEqual(self.shop.fixes(number), 0, self.shop.output)
        self.shop.write("engine/pay.txt", f"{self.shop.holds('engine/pay.txt')}checks who asks, {number}\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(f"check who asks, {number}"), 0, self.shop.output)

    def test_a_problem_found_holds_the_push_until_it_is_fixed(self):
        self.found(READ)

        self.assertFalse(self.shop.pushes_to_trunk())
        self.assertTrue(self.shop.said(READ))

        self.fixed(1)

        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_each_problem_has_to_be_settled(self):
        self.found(READ, GUESS)
        self.fixed(2)

        self.assertFalse(self.shop.pushes_to_trunk())
        self.assertTrue(self.shop.said(READ))
        self.assertFalse(self.shop.said(GUESS))

    def test_the_developer_may_choose_to_ship_one_unfixed(self):
        self.found(READ)

        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle unfixed 1"), "ask")
        self.assertTrue(self.shop.said(READ))
        self.assertEqual(self.shop.ships_unfixed(1), 0, self.shop.output)

        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_a_change_with_nothing_found_is_pushed(self):
        self.found()

        self.assertTrue(self.shop.said("found nothing"))
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_the_agent_is_told_to_keep_the_details_out_of_mainline(self):
        self.found(READ)

        self.assertTrue(self.shop.said("A security problem needs your decision"))

    def test_another_check_waits_until_each_problem_is_settled(self):
        self.found(READ)
        self.shop.security_will_find()

        self.assertNotEqual(self.shop.secure(), 0)
        self.assertTrue(self.shop.said(READ))
        self.assertFalse(self.shop.pushes_to_trunk())

    # An unfixed problem stays out of Mainline.

    def test_only_those_fixed_are_given_to_record(self):
        self.found(READ, GUESS)
        self.shop.ships_unfixed(2)
        self.fixed(1)

        self.assertEqual(self.shop.heads_ups_to_record(), [READ])

    def test_nothing_is_given_to_record_when_none_was_fixed(self):
        self.found(READ)
        self.shop.ships_unfixed(1)

        self.assertEqual(self.shop.heads_ups_to_record(), [])
        self.assertTrue(self.shop.said("Tell Mainline nothing"))

    def test_one_fixed_earlier_is_still_given_after_another_check(self):
        self.found(READ)
        self.fixed(1)
        self.found(GUESS)
        self.fixed(2)

        self.assertEqual(self.shop.heads_ups_to_record(), [READ, GUESS])

    # Fixing one.

    def test_the_agent_may_change_the_code_only_while_it_fixes_one(self):
        self.found(READ)
        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")

        self.shop.fixes(1)

        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.assertEqual(self.shop.edits("checks/cards.sh"), "deny")

    def test_a_fix_the_suite_refuses_settles_nothing(self):
        self.found(READ)
        self.shop.fixes(1)
        self.shop.write("engine/pay.txt", "takes nothing\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertNotEqual(self.shop.commit("check who asks"), 0)
        self.assertEqual(self.shop.drop(), 0, self.shop.output)
        self.assertFalse(self.shop.pushes_to_trunk())

    def test_one_settled_or_never_found_is_not_fixed(self):
        self.assertNotEqual(self.shop.fixes(1), 0)
        self.found(READ)
        for number in (0, 2, -1):
            self.assertNotEqual(self.shop.fixes(number), 0, number)
        self.fixed(1)

        self.assertNotEqual(self.shop.fixes(1), 0)
        self.assertNotEqual(self.shop.ships_unfixed(1), 0)

    def test_the_check_waits_for_the_scenario_to_be_committed(self):
        self.shop.scenario_is_red("invoices", "Pay by invoice")
        self.shop.security_will_find(READ)

        self.assertNotEqual(self.shop.secure(), 0)
        self.assertEqual(self.shop.runs("security"), [])


if __name__ == "__main__":
    unittest.main()

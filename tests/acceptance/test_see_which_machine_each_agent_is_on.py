"""Mainline story: I can see which machine each of my coding agents is on."""

from dsl.cycle import CycleDSL
from dsl.scenario import Scenario


class ICanSeeWhichMachineEachOfMyCodingAgentsIsOn(CycleDSL, Scenario):
    def test_my_machine_is_named_once_i_turn_it_on(self):
        self.turn_on_naming_my_machine()

        self.start_story()
        self.run_tester(writing="a good test")

        self.assertTrue(self.cycle_went_on())
        self.assertTrue(self.computers_own_name())
        self.assertEqual(self.machine_mainline_was_told(),
                         self.computers_own_name())

    def test_no_machine_is_named_until_i_turn_it_on(self):
        self.start_story()
        self.run_tester(writing="a good test")

        self.assertTrue(self.cycle_went_on())
        self.assertIsNone(self.machine_mainline_was_told())

"""Mainline story: the developer answers when the tester's new test already
passes."""

from dsl.cycle import CycleDSL
from dsl.scenario import Scenario


class TheDeveloperAnswersWhenTheTestersNewTestAlreadyPasses(CycleDSL, Scenario):
    def test_a_passing_test_waits_for_the_developers_answer(self):
        self.start_story()

        self.run_tester_writing_a_passing_test()

        self.assertFalse(self.cycle_went_on())
        self.assertTrue(self.cycle_waits_for_the_developer())
        self.assertTrue(self.tester_test_is_kept())

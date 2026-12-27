"""Mainline story: my Grok agent builds a story on the default play, as
Claude Code does."""

from dsl.grok import GrokDSL
from dsl.scenario import Scenario


class MyGrokAgentBuildsAStoryOnTheDefaultPlay(GrokDSL, Scenario):
    def test_grok_works_a_story_on_the_default_play(self):
        self.a_repo_on_the_default_play()
        self.grok_signed_in_to_mainline_with_write_access()

        self.ask_grok_to_work_on_a_story()

        self.assertTrue(self.grok_wrote_each_scenarios_test())
        self.assertTrue(self.grok_saw_the_test_fail())
        self.assertTrue(self.grok_built_the_scenario())

    def test_a_test_that_already_passes_stops_grok(self):
        self.a_repo_on_the_default_play()
        self.grok_signed_in_to_mainline_with_write_access()
        self.grok_has_written_the_test_for_a_scenario_on_the_default_play()

        self.the_test_passes_before_any_code_is_written()

        self.assertTrue(self.grok_stops_and_asks())
        self.assertTrue(self.the_storys_history_says_why())

    def test_grok_stops_for_the_walkthrough(self):
        self.a_repo_on_the_default_play()
        self.grok_signed_in_to_mainline_with_write_access()
        self.every_scenario_on_the_story_has_a_passing_test()

        self.grok_finishes_building()

        self.assertTrue(self.grok_stops_and_prepares_the_walkthrough())
        self.assertFalse(self.grok_marked_scenarios_done())

    def test_i_check_my_machine_from_grok(self):
        self.grok_with_the_mainline_plugin_installed()

        self.ask_grok_to_check_this_machine_for_mainline()

        self.assertTrue(self.the_results_show_under_your_machine())

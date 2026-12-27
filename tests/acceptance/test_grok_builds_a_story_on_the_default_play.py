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

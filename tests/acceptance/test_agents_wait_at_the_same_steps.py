"""Mainline story: a team chooses which steps of the cycle wait for a person's
yes, and agents in Codex and Claude Code wait at the same steps."""

from dsl.cycle import CycleDSL
from dsl.scenario import Scenario

APPS = ("Claude Code", "Codex")


class AgentsInCodexAndClaudeCodeWaitAtTheSameSteps(CycleDSL, Scenario):
    def test_both_stop_at_the_steps_the_team_marked(self):
        self.assertEqual([self.steps_that_stop_for_a_yes(app, marked=["suite", "migration"]) for app in APPS],
                         [["suite", "migration"]] * 2)

    def test_both_go_on_at_the_steps_the_team_didnt_mark(self):
        self.assertEqual([self.steps_that_stop_for_a_yes(app, marked=[]) for app in APPS], [[]] * 2)

    def test_both_ask_before_the_first_story_starts_in_a_checkout(self):
        self.assertEqual([self.steps_that_stop_for_a_yes(app, marked=[], first_here=True) for app in APPS], [["suite"]] * 2)

    def test_both_tell_one_step_from_another(self):
        self.assertEqual([self.steps_that_stop_for_a_yes(app, marked=["migration"]) for app in APPS], [["migration"]] * 2)
        self.assertEqual([self.steps_that_stop_for_a_yes(app, marked=["suite"]) for app in APPS], [["suite"]] * 2)

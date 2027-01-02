"""Mainline story CA9EA6B2: when a plugin keeps its agent's turn from ending,
and when it lets it end."""

import unittest

from drivers import Driver
from drivers.shop import OWN_STORY

APP = "Claude Code"


class EndsATurn(unittest.TestCase):
    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.driver.agent_works_a_story(APP)

    def held(self, words):
        self.driver.agent_says(words, APP)
        self.driver.agents_turn_ends(APP, None)
        return self.driver.agents_turn_is_held(APP)

    def test_a_question_to_the_person_holds_the_turn_wherever_it_is_said(self):
        for words in ("Shall I push?", "Shall I push? I recommend it.", "**Shall I push?**", "Two ways:\n\n- Keep it?\n- Drop it?",
                      "It's done.\n\nShall I push (to trunk)?\n\nNothing waits on it.", "プッシュしますか？"):
            with self.subTest(words=words):
                self.assertTrue(self.held(words))

    def test_a_question_mark_that_asks_the_person_nothing_holds_no_turn(self):
        for words in ("It opens /orders?page=2 now.", "The card says \"Shall I push?\" now.", "The card says “Shall I push?” now.",
                      "`Shall I push?` is its text.", "It asks:\n\n> Shall I push?\n\nas before.", "```\nputs 'Shall I push?'\n```\nIt runs.",
                      "## What changed?\n\nOne file.", ""):
            with self.subTest(words=words):
                self.assertFalse(self.held(words))

    def test_a_turn_that_ended_with_no_message_is_not_held(self):
        for words in (None, 7):
            with self.subTest(words=words):
                self.assertFalse(self.held(words))

    def test_reading_a_story_is_not_working_it(self):
        reader = Driver()
        self.addCleanup(reader.close)
        app = reader._app(APP)
        reader._run_hook(app, "PreToolUse", app.about_to_call("get_story", {"story_id": OWN_STORY})).communicate(timeout=5)
        reader.agent_says("Shall I push?", APP)
        reader.agents_turn_ends(APP, None)

        self.assertFalse(reader.agents_turn_is_held(APP))

    def test_a_question_answered_in_mainline_before_the_turn_was_over_holds_nothing(self):
        self.driver.agent_asks(APP)
        self.driver.pick_an_answer(APP)

        self.assertFalse(self.held("Shall I push?"))

    def test_a_question_since_the_last_answer_holds_the_turn(self):
        self.driver.agent_asks(APP)
        self.driver.pick_an_answer(APP)
        self.driver.agents_turn_ends(APP, None)
        self.assertTrue(self.driver.agent_carries_on(APP))

        self.assertTrue(self.held("Shall I push?"))

"""Mainline story CA9EA6B2: when a plugin keeps its agent's turn from ending,
and when it lets it end."""

import json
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
                self.assertEqual((self.held(words), self.held("Done.")), (True, False))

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

    def test_an_answer_that_reaches_the_agent_as_its_turn_ends_doesnt_have_it_sent_to_ask_again(self):
        self.driver.agent_asks(APP)
        self.driver.pick_an_answer(APP)
        app = self.driver._app(APP)
        self.driver._run_hook(app, "Stop", app.turn_over()).communicate(timeout=5)

        self.assertFalse(self.held("Shall I push?"))

    def test_a_question_refused_since_the_last_answer_holds_the_turn(self):
        self.driver.agent_asks(APP)
        self.driver.pick_an_answer(APP)
        self.held("Shall I push?")
        self.driver.agent_asks_in_vain(APP)

        self.assertTrue(self.held("Shall I tag it too?"))

    def test_a_question_since_the_last_answer_holds_the_turn(self):
        self.driver.agent_asks(APP)
        self.driver.pick_an_answer(APP)
        self.held("Shall I push?")
        self.assertTrue(self.driver.agent_carries_on(APP))

        self.assertTrue(self.held("Shall I tag it too?"))

    def test_why_not_ends_no_turn_before_the_agent_has_tried_or_been_told_to(self):
        why_not = "Shall I push?\n\nNot in Mainline: I didn't try."

        self.assertTrue(self.held(why_not))
        self.assertFalse(self.held(why_not))
        self.assertTrue(self.held(why_not))

    def test_why_not_can_be_what_mainline_said_word_for_word(self):
        for why in ('"Story write access has ended."', "`Story write access has ended.`"):
            with self.subTest(why=why):
                self.driver.agent_asks_in_vain(APP)

                self.assertFalse(self.held(f"Shall I push?\n\nNot in Mainline: {why}"))

    def test_why_not_has_to_say_why_on_a_line_of_its_own(self):
        self.driver.agent_asks_in_vain(APP)
        for words in ("Shall I push? Not in Mainline: no.", "Shall I push?\n\nNot in Mainline:", "Shall I push?\n\n`Not in Mainline: no`"):
            with self.subTest(words=words):
                self.assertTrue(self.held(words))

    def test_an_agent_that_neither_asks_nor_says_why_is_let_go_and_its_person_told(self):
        self.assertEqual([self.held("Shall I push?") for _ in range(4)], [True, True, True, False])

        said = json.loads(self.driver._checks[APP][0].communicate()[0])

        self.assertIn("isn't in Mainline", said["systemMessage"])
        self.assertTrue(self.held("Shall I push?"))

    def test_the_agent_sent_to_mainline_is_told_to_say_nothing_there_of_a_security_problem(self):
        self.driver.agent_says("The security check found a way past sign-in. Shall I push anyway?", APP)
        self.driver.agents_turn_ends(APP, None)
        told = self.driver._held_with(APP)

        self.assertIn("security problem", told)
        self.assertNotIn("past sign-in", told)

    def told_the_person(self):
        said = self.driver._checks[APP][0].communicate()[0]
        return json.loads(said).get("systemMessage") if said else None

    def test_an_agent_that_says_why_not_and_never_tried_is_told_on_to_its_person(self):
        self.held("Shall I push?")
        self.assertFalse(self.held("Shall I push?\n\nNot in Mainline: it refused."))

        self.assertIn("didn't try", self.told_the_person() or "")

        self.driver.agent_asks_in_vain(APP)
        self.assertFalse(self.held("Shall I push?\n\nNot in Mainline: it refused."))

        self.assertNotIn("didn't try", self.told_the_person() or "")

    def test_why_not_is_said_to_be_the_agents_word_when_mainline_can_be_reached(self):
        self.driver.agent_asks_in_vain(APP)
        self.assertFalse(self.held("Shall I push?\n\nNot in Mainline: it refused."))

        self.assertIn("only your agent's word", self.told_the_person() or "")

    def test_nothing_is_added_to_why_not_when_mainline_is_away(self):
        self.driver.mainline_goes_away()
        self.driver.agent_asks_in_vain(APP)
        self.assertFalse(self.held("Shall I push?\n\nNot in Mainline: it can't be reached."))

        self.assertIsNone(self.told_the_person())

    def test_a_question_open_on_another_story_is_still_waited_for_once_this_one_cant_be_asked(self):
        self.driver.agent_asks(APP)
        app = self.driver._app(APP)
        other = {"story_id": "ffffffff-0000-4000-8000-000000000000", "capability": "builder"}
        self.driver._run_hook(app, "PreToolUse", app.about_to_call("record_run_start", other)).communicate(timeout=5)
        self.held("Shall I push?")
        self.assertFalse(self.held("Shall I push?\n\nNot in Mainline: it refused."))

        self.assertTrue(self.driver.agent_is_waiting(APP))

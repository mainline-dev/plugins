"""Mainline story CA9EA6B2: Every question my agent asks me about a story is in
Mainline too."""

from dsl.scenario import Scenario
from dsl.waiting import EVERY_APP, HELD_IN, WaitingDSL


class EveryQuestionMyAgentAsksMeAboutAStoryIsInMainlineToo(WaitingDSL, Scenario):
    def test_a_question_asked_only_in_the_app(self):
        for app in HELD_IN:
            with self.subTest(app=app):
                self.agent_works_a_story(app)
                self.agent_says("The cycle can't close by itself. Shall I give it up?", app)
                self.agents_turn_ends(app)

                self.assertTrue(self.agent_is_sent_to_ask_in_mainline(app))

                self.agents_turn_ends(app)

                self.assertTrue(self.agent_is_sent_to_ask_in_mainline(app))

                self.agent_asks(app)
                self.agents_turn_ends(app)

                self.assertTrue(self.agent_is_waiting(app))
                self.assertFalse(self.agent_is_sent_to_ask_in_mainline(app))

    def test_no_question_nothing_held_up(self):
        for app in HELD_IN:
            with self.subTest(app=app):
                self.agent_says("All done. What do you want next?", app)
                self.agents_turn_ends(app)

                self.assertEqual((self.agent_stops(app), self.agents_turn_is_held(app)), (True, False))

                self.agent_works_a_story(app)
                self.agent_says("The second scenario passes, so I'm going on to the third.", app)
                self.agents_turn_ends(app)

                self.assertEqual((self.agent_stops(app), self.agents_turn_is_held(app)), (True, False))

    def test_mainline_cant_take_the_question(self):
        for app in HELD_IN:
            with self.subTest(app=app, mainline="refuses"):
                self.agent_works_a_story(app)
                self.agent_asks_but_mainline_refuses(app)
                self.agents_question_ends_its_turn_only_with_why_not(app)
        self.mainline_goes_away()
        for app in HELD_IN:
            with self.subTest(app=app, mainline="is away"):
                self.agent_asks_with_mainline_away(app)
                self.agents_question_ends_its_turn_only_with_why_not(app)

    def agents_question_ends_its_turn_only_with_why_not(self, app):
        self.agent_says("Shall I give the cycle up?", app)
        self.agents_turn_ends(app)

        self.assertTrue(self.agent_is_sent_to_say_why_not(app))

        self.agent_says("Shall I give the cycle up?\n\n**Not in Mainline:** it didn't take the question.", app)
        self.agents_turn_ends(app)

        self.assertEqual((self.agent_stops(app), self.agents_turn_is_held(app)), (True, False))

    def test_ready_waits_for_my_decision(self):
        for app in EVERY_APP:
            with self.subTest(app=app):
                self.agent_says_ready(app)

                self.assertFalse(self.mainline_is_told_the_cycle_still_owes())

        self.cycle_cant_close_without_my_decision()
        for app in EVERY_APP:
            with self.subTest(app=app):
                self.agent_says_ready(app)

                self.assertTrue(self.mainline_is_told_the_cycle_still_owes())

                self.agent_says_ready(app, from_another_repo=True)

                self.assertTrue(self.mainline_is_told_the_cycle_still_owes())

        self.i_decide_to_give_the_story_up()
        self.agent_says_ready(from_another_repo=True)

        self.assertFalse(self.mainline_is_told_the_cycle_still_owes())

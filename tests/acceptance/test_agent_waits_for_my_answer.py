"""Mainline story: My agent waits for my answer and carries on by itself,
whichever app it runs in."""

from dsl.scenario import Scenario
from dsl.waiting import EVERY_APP, WaitingDSL


class MyAgentWaitsForMyAnswerAndCarriesOnByItself(WaitingDSL, Scenario):
    def test_my_answer_wakes_my_agent(self):
        self.agent_asks()
        self.agents_turn_ends()

        self.assertTrue(self.agent_is_waiting())

        self.pick_an_answer()

        self.assertTrue(self.agent_carries_on())

    def test_no_question_no_waiting(self):
        self.agents_turn_ends()

        self.assertTrue(self.agent_stops())

        self.agent_asks()
        self.pick_an_answer()
        self.agents_turn_ends()

        self.assertTrue(self.agent_carries_on())

        self.agents_turn_ends()

        self.assertTrue(self.agent_stops())

    def test_a_wait_that_runs_out_ends_cleanly(self):
        self.agent_asks()
        self.agents_turn_ends(waits_at_most=1)

        self.assertTrue(self.agent_is_waiting())
        self.assertTrue(self.agent_stops())

        self.pick_an_answer()
        self.agents_turn_ends()

        self.assertTrue(self.agent_carries_on())

    def test_answering_in_the_app_still_works(self):
        self.agent_asks()
        self.agents_turn_ends()

        self.assertTrue(self.agent_is_waiting())
        self.assertTrue(self.can_type_while_it_waits())

        self.answer_in_the_app()

        self.assertTrue(self.agent_is_left_to_its_work())

    def test_the_same_in_every_app(self):
        for app in EVERY_APP:
            self.agent_asks(app)
            self.agents_turn_ends(app)

        for app in EVERY_APP:
            with self.subTest(app=app):
                self.assertTrue(self.agent_is_waiting(app))

                self.pick_an_answer(app)

                self.assertTrue(self.agent_carries_on(app))

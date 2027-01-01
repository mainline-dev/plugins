"""Mainline story: My agent waits for my answer and carries on by itself,
whichever app it runs in."""

from dsl.scenario import Scenario
from dsl.waiting import WaitingDSL


class MyAgentWaitsForMyAnswerAndCarriesOnByItself(WaitingDSL, Scenario):
    def test_my_answer_wakes_my_agent(self):
        self.agent_asks()
        self.agents_turn_ends()

        self.assertTrue(self.agent_is_waiting())

        self.pick_an_answer()

        self.assertTrue(self.agent_carries_on())

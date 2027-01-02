"""Steps for a coding agent that stops to ask its person something, with the
Mainline plugin in its app. The plugin's own hooks are real, run as the app
runs them. The app and Mainline are stood in for."""

CLAUDE_CODE = "Claude Code"
EVERY_APP = (CLAUDE_CODE, "Codex", "Antigravity", "Grok")
# The apps that give a plugin the agent's last message as its turn ends, and
# let it keep the turn from ending.
HELD_IN = (CLAUDE_CODE, "Codex")


class WaitingDSL:
    def agent_works_a_story(self, app=CLAUDE_CODE):
        """The coding agent in the app starts its story."""
        self.driver.agent_works_a_story(app)

    def agent_says(self, words, app=CLAUDE_CODE):
        """What the coding agent in the app last says to its person there
        before its turn ends, from here on."""
        self.driver.agent_says(words, app)

    def agent_asks_but_mainline_refuses(self, app=CLAUDE_CODE):
        """The coding agent in the app asks its person a question on its
        story, and Mainline refuses it."""
        self.driver.agent_asks_in_vain(app)

    def mainline_goes_away(self):
        """Mainline can't be reached from here on."""
        self.driver.mainline_goes_away()

    def agent_asks_with_mainline_away(self, app=CLAUDE_CODE):
        """The coding agent in the app asks its person a question on its
        story, and gets no answer from Mainline."""
        self.driver.agent_asks_in_vain(app)

    def agent_is_sent_to_say_why_not(self, app=CLAUDE_CODE):
        """Whether the plugin in the app kept the agent's turn from ending,
        and told it to say in the app why its question isn't in Mainline."""
        return self.driver.agent_is_sent_to_say_why_not(app)

    def cycle_cant_close_without_my_decision(self):
        """The agent's story has a scenario committed, and its cycle there
        owes a security check nobody can run any more."""
        self.driver.cycle_cant_close()

    def i_decide_to_give_the_story_up(self):
        """The person has the agent end the cycle with what it owes undone."""
        self.driver.gives_the_cycle_up()

    def agent_says_ready(self, app=CLAUDE_CODE, from_another_repo=False):
        """The coding agent in the app says its story is ready for its
        walkthrough, from the checkout the story is worked in, or from that
        of another repo."""
        self.driver.agent_says_ready(app, from_another_repo)

    def mainline_is_told_the_cycle_still_owes(self):
        """Whether the plugin told Mainline, as the agent last said its story
        is ready, that its cycle still owes something."""
        return self.driver.mainline_is_told_the_cycle_still_owes()

    def agents_turn_is_held(self, app=CLAUDE_CODE):
        """Whether the plugin in the app kept the agent's turn from ending,
        for whatever reason."""
        return self.driver.agents_turn_is_held(app)

    def agent_is_sent_to_ask_in_mainline(self, app=CLAUDE_CODE):
        """Whether the plugin in the app kept the agent's turn from ending,
        and told it to ask its question on its story in Mainline."""
        return self.driver.agent_is_sent_to_ask_in_mainline(app)

    def agent_asks(self, app=CLAUDE_CODE):
        """The coding agent in the app asks its person a question on its
        story, and Mainline takes it."""
        self.driver.agent_asks(app)

    def agents_turn_ends(self, app=CLAUDE_CODE, waits_at_most=None):
        """The coding agent in the app finishes its turn. waits_at_most is how
        many seconds the plugin waits there before its wait runs out. Left
        out, the wait outlasts the test."""
        self.driver.agents_turn_ends(app, waits_at_most)

    def pick_an_answer(self, app=CLAUDE_CODE):
        """The person picks an answer in Mainline to the question the agent
        in the app asked last."""
        self.driver.pick_an_answer(app)

    def agent_is_waiting(self, app=CLAUDE_CODE):
        """Whether the plugin in the app is waiting for an answer."""
        return self.driver.agent_is_waiting(app)

    def agent_carries_on(self, app=CLAUDE_CODE):
        """Whether the app has its agent carry on after its turn ended, told
        to read the answer on its story. Waits for the plugin to be done."""
        return self.driver.agent_carries_on(app)

    def agent_stops(self, app=CLAUDE_CODE):
        """Whether the plugin in the app lets its agent's turn end there and
        then: it waits for nothing, and says nothing."""
        return self.driver.agent_stops(app)

    def can_type_while_it_waits(self, app=CLAUDE_CODE):
        """Whether the app takes what the person types, there and then, while
        the plugin waits."""
        return self.driver.can_type_while_it_waits(app)

    def answer_in_the_app(self, app=CLAUDE_CODE):
        """The person answers the agent in the app itself. The agent tells
        Mainline it has started work again, as its instructions say."""
        self.driver.answer_in_the_app(app)

    def agent_is_left_to_its_work(self, app=CLAUDE_CODE):
        """Whether the plugin stops waiting, and says nothing to the agent."""
        return self.driver.agent_stops(app)

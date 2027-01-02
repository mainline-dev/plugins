"""How a story is pushed to a trunk that others push to, in the made-up
shop."""

import re

from drivers.cycle import LINE
from drivers.shop import Shop


class PushingDriver:
    def start_story_on_a_trunk(self):
        self.shop = Shop()
        self.to_close.append(self.shop)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.trunk_is("green")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=LINE))
        assert self.cycle_went_on(), self.shop.output

    def agent_also_writes(self, path):
        self.shop.write(path, "written by the agent\n")

    def trunk_moves(self, writing):
        self.shop.trunk_moves(writing, "written by a mate\n")

    def trunk_will_move_while_the_suite_runs(self, writing):
        self.shop.trunk_will_move_while_the_suite_runs(writing, "written by a mate")

    def trunk_turns_red(self, writing):
        self.trunk_moves(writing)
        self.shop.trunk_is("red", broken_by=self.shop.trunk_is_at())

    def push_story(self):
        self.shop.push()

    def cycle_asked_the_developer(self):
        return bool(self.shop.asked())

    def files_the_question_names(self):
        return sorted({path for asked in self.shop.asked() for path in re.findall(r"engine/\w+\.txt", asked["question"])})

    def commits_on_trunk(self):
        return self.shop.trunks_commits()

    def suite_passed_on_what_trunk_has(self):
        return self.shop.suite_last_passed_on() == self.shop.trunk_is_at()

"""Steps for pushing a story with mainline-cycle to a trunk that others push
to as well. Git, the trunk and the cycle are real."""


class PushingDSL:
    def start_story_on_a_trunk(self):
        """The coding agent starts the cycle on a story in the shop's repo,
        on a branch that follows a trunk others push to. Mainline says that
        trunk is green."""
        self._driver_step("start_story_on_a_trunk")()

    def agent_also_writes(self, path):
        """The coding agent writes that file too, as part of the code the
        scenario needs."""
        self._driver_step("agent_also_writes")(path)

    def trunk_moves(self, writing):
        """Somebody else pushes a commit to trunk that writes that file, and
        is called 'trunk writes' and the file's path."""
        self._driver_step("trunk_moves")(writing)

    def trunk_will_move_while_the_suite_runs(self, writing):
        """Somebody else pushes such a commit to trunk, once, while the suite
        next runs."""
        self._driver_step("trunk_will_move_while_the_suite_runs")(writing)

    def trunk_turns_red(self, writing):
        """Somebody else pushes such a commit to trunk, and the pipeline fails
        on it, so Mainline says that trunk is red from that commit."""
        self._driver_step("trunk_turns_red")(writing)

    def push_story(self):
        """The agent has the cycle push the story's commits to trunk.
        cycle_went_on says whether the cycle did."""
        self._driver_step("push_story")()

    def cycle_asked_the_developer(self):
        """Whether the cycle, the last time it was run, left a question for
        the developer."""
        return self._driver_step("cycle_asked_the_developer")()

    def files_the_question_names(self):
        """The files of the shop's code named in the question the cycle last
        left for the developer, as they see it in Mainline, in order of name.
        Empty when it left none."""
        return self._driver_step("files_the_question_names")()

    def commits_on_trunk(self):
        """The first line of each commit trunk has, oldest first."""
        return self._driver_step("commits_on_trunk")()

    def suite_passed_on_what_trunk_has(self):
        """Whether the last run of the suite passed, and ran on the very
        commit that trunk is at now."""
        return self._driver_step("suite_passed_on_what_trunk_has")()

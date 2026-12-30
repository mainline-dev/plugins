"""Steps for working a story with mainline-cycle: a coding agent in a made-up
shop's repo, on the scenario "Pay by card" unless a step is told another. Git
and the cycle are real. The tester and Mainline are stood in for."""

SCENARIO = "Pay by card"


class CycleDSL:
    def start_story(self):
        """The coding agent starts the cycle on a story in the shop's repo,
        whose suite passes and writes a JUnit report."""
        self.driver.start_story()

    def run_tester(self, scenario=SCENARIO, writing="a good test"):
        """The agent has the cycle run the tester on the scenario. What the
        tester writes is 'a good test', which fails because the behaviour is
        missing, 'a test that does not compile' or 'a test with a typo',
        which fails before it reaches the behaviour."""
        self.driver.run_tester(scenario, writing)

    def send_the_test_back(self, scenario=SCENARIO, writing="a good test"):
        """The agent tells the cycle the tester's test fails for the wrong
        reason. The tester runs again, and writes as run_tester says."""
        self.driver.send_the_test_back(scenario, writing)

    def build_scenario(self, scenario=SCENARIO):
        """The agent writes the code the scenario needs, and has the cycle
        check it."""
        self.driver.build_scenario(scenario)

    def commit_scenario(self, message):
        """The agent has the cycle commit the scenario, with that message."""
        self.driver.commit_scenario(message)

    def cycle_went_on(self):
        """Whether the cycle did the last thing it was asked, or refused."""
        return self.driver.cycle_went_on()

    def what_the_cycle_said(self):
        """All the cycle said to the agent the last time it was run."""
        return self.driver.what_the_cycle_said()

    def agent_may_edit_the_code(self):
        """Whether the cycle lets the coding agent change the code of the repo
        it is working in (here, the made-up shop's) now. It may not until the
        tester's test has failed."""
        return self.driver.agent_may_edit_the_code()

    def failure_given_to_the_tester(self):
        """The failure the tester was given on its last run, or None when it
        was given none and started afresh."""
        return self.driver.failure_given_to_the_tester()

    def run_tester_writing_a_passing_test(self, scenario=SCENARIO):
        """The agent has the cycle run the tester on the scenario, and the
        test the tester writes already passes, so the cycle sees it pass."""
        self._driver_step("run_tester_writing_a_passing_test")(scenario)

    def tester_test_is_kept(self, scenario=SCENARIO):
        """Whether the tester's test for the scenario is still in the repo,
        neither thrown away nor sent back to the tester."""
        return self._driver_step("tester_test_is_kept")(scenario)

    def cycle_waits_for_the_developer(self):
        """Whether the cycle is waiting for the developer to answer what to do
        about the tester's test, before it goes on."""
        return self._driver_step("cycle_waits_for_the_developer")()

    def say_the_scenario_is_already_built(self, scenario=SCENARIO):
        """The developer answers the waiting cycle that the scenario is
        already built, so the tester's passing test needs no new code."""
        self._driver_step("say_the_scenario_is_already_built")(scenario)

    def mainline_was_told_already_built(self, scenario=SCENARIO):
        """Whether Mainline was told the scenario is already built."""
        return self._driver_step("mainline_was_told_already_built")(scenario)

    def tester_test_is_committed_as_the_scenarios_test(self, scenario=SCENARIO):
        """Whether the tester's test is in a commit of the story, as the test
        of that scenario."""
        return self._driver_step(
            "tester_test_is_committed_as_the_scenarios_test")(scenario)

    def say_the_test_doesnt_test_the_scenario(self, scenario=SCENARIO,
                                              writing="a good test"):
        """The developer answers the waiting cycle that the tester's passing
        test doesn't test the scenario. The tester runs again, and writes as
        run_tester says."""
        self._driver_step("say_the_test_doesnt_test_the_scenario")(
            scenario, writing)

    def mainline_was_told_the_test_is_wrong(self, scenario=SCENARIO):
        """Whether Mainline was told the tester's test doesn't test the
        scenario."""
        return self._driver_step("mainline_was_told_the_test_is_wrong")(scenario)

    def passing_test_was_taken_back(self, scenario=SCENARIO):
        """Whether the passing test the tester first wrote for the scenario
        is gone from the repo, neither committed nor left in the work tree."""
        return self._driver_step("passing_test_was_taken_back")(scenario)

    def times_the_tester_ran(self, scenario=SCENARIO):
        """How many times the cycle has run the tester on the scenario."""
        return self._driver_step("times_the_tester_ran")(scenario)

    def specialists_the_plugin_offers(self):
        """The names of the specialists the plugin offers the agent to run,
        such as 'tester', as a list."""
        return self._driver_step("specialists_the_plugin_offers")()

    def suggest_refactorings(self, titles):
        """The refactorer has looked at the built story and suggested
        refactorings with these titles, which Mainline now holds. None is
        picked yet."""
        self._driver_step("suggest_refactorings")(titles)

    def pick_refactoring(self, title):
        """The developer picks the suggested refactoring of that title, in
        Mainline, to be made."""
        self._driver_step("pick_refactoring")(title)

    def start_refactoring(self, title):
        """The coding agent has the cycle start the picked refactoring of that
        title, to make it itself. cycle_went_on says whether the cycle did."""
        self._driver_step("start_refactoring")(title)

    def make_refactoring(self, title, failing=None):
        """The coding agent changes the shop's code to make the refactoring of
        that title, which the cycle has started, in place of any change it
        made for it before. The shop's repo has a linter as well as a suite.
        failing says which one the change fails, 'the linter' or 'the suite',
        while the other passes. With None, both pass."""
        self._driver_step("make_refactoring")(title, failing)

    def commit_refactoring(self, title):
        """The agent has the cycle check the refactoring of that title and
        commit it. cycle_went_on says whether the cycle did, or refused."""
        self._driver_step("commit_refactoring")(title)

    def last_commit_is_only_the_refactoring(self, title):
        """Whether the newest commit in the shop's repo holds the whole change
        the agent made for the refactoring of that title, and no other
        change."""
        return self._driver_step("last_commit_is_only_the_refactoring")(title)

    def last_commit_has_the_storys_id(self):
        """Whether the message of the newest commit in the shop's repo, as git
        holds it, has the ID of the story the cycle was started on."""
        return self._driver_step("last_commit_has_the_storys_id")()

    def last_commit_trailers(self):
        """The trailers git reads at the end of the newest commit's message in
        the shop's repo, each a whole line such as 'Name: value', as a list."""
        return self._driver_step("last_commit_trailers")()

    def change_acceptance_test(self, scenario=SCENARIO):
        """The coding agent goes to change the acceptance test already
        committed for the scenario, the way it edits any file of the shop's
        repo. The change is made only if the cycle lets it through."""
        self._driver_step("change_acceptance_test")(scenario)

    def cycle_refused_the_change(self):
        """Whether the cycle itself refused the last change the agent went to
        make to a file. False when it let the change through."""
        return self._driver_step("cycle_refused_the_change")()

    def acceptance_test_is_as_committed(self, scenario=SCENARIO):
        """Whether the scenario's acceptance test, in the work tree, still
        reads just as it did when the scenario was committed."""
        return self._driver_step("acceptance_test_is_as_committed")(scenario)

    def cycle_showed_what_failed(self, failing):
        """Whether the cycle, the last time it was run, showed the agent what
        failed in 'the linter' or 'the suite': the linter's own complaint, or
        the name of the failing test with its failure. Only saying that the
        linter or the suite failed isn't enough."""
        return self._driver_step("cycle_showed_what_failed")(failing)

    def refactorer_jobs_started(self):
        """How many jobs for the refactorer have been started on the story so
        far, whether to suggest refactorings or to make one, as a number."""
        return self._driver_step("refactorer_jobs_started")()

    def turn_on_naming_my_machine(self):
        """The developer, who has the Mainline plugin, turns on naming their
        machine, the way the plugin has them do it. Nobody types a name for
        the machine. It is done before the agent starts a story."""
        self._driver_step("turn_on_naming_my_machine")()

    def machine_mainline_was_told(self):
        """The name of the machine the coding agent is on, as the stand-in for
        Mainline last received it while the agent worked the story, or None
        when it was told none."""
        return self._driver_step("machine_mainline_was_told")()

    def computers_own_name(self):
        """The name the computer running this test has for itself, asked of
        the operating system and not of the plugin."""
        return self._driver_step("computers_own_name")()

    def _driver_step(self, name):
        if not hasattr(self.driver, name):
            raise NotImplementedError(f"not built yet: driver.{name}")
        return getattr(self.driver, name)

    def commits_of_the_story(self):
        """The first line of each commit the cycle made, oldest first, without
        the story's ID in front."""
        return self.driver.commits_of_the_story()

    def steps_that_stop_for_a_yes(self, app, marked, first_here=False):
        """The coding agent in that app, 'Claude Code' or 'Codex', works a
        story of its own in the shop's repo as far as a build that needs a
        migration. The team has marked these steps, of 'suite' and
        'migration', as those that wait. The steps it stopped at until its
        person said yes, in the order it came to them."""
        return self._driver_step("steps_that_stop_for_a_yes")(app, marked, first_here)

"""Steps for a story built in the plugins repo itself, with its own suite."""


class PluginsRepoDSL:
    def start_plugins_story(self):
        """A coding agent starts the cycle on a story in a clone of the
        plugins repo, with the command that runs the repo's whole suite."""
        self.driver.start_plugins_story()

    def run_tester_on_plugin_scenario(self, test, which):
        """The cycle runs the tester on a scenario, and the tester writes a
        test of that name, such as 'test_pay_by_card'. Which kind of test is
        'for missing behaviour', when it uses a step nobody has built,
        'that does not compile', or 'that cannot load', when it compiles and
        stops before its first test."""
        self.driver.run_tester_on_plugin_scenario(test, which)

    def tester_changed_only_tests_and_the_dsl(self):
        """Whether the tester changed something, all of it is acceptance tests
        and DSL steps, and none of it goes round the DSL."""
        return self.driver.tester_changed_only_tests_and_the_dsl()

    def step_the_failure_says_is_missing(self):
        """The DSL step the cycle's account of the failure says nobody has
        built, or None when it names none."""
        return self.driver.step_the_failure_says_is_missing()

    def build_plugin_scenario(self, leaving_the_test=None):
        """The coding agent builds what the tester's test needs, and has the
        cycle check it. It may leave the test 'skipped'."""
        self.driver.build_plugin_scenario(leaving_the_test)

    def how_the_cycle_says_it_ended(self, test):
        """How the cycle says that test ended when the suite last ran:
        'failed', 'passed', 'skipped' or 'never ran'."""
        return self.driver.how_the_cycle_says_it_ended(test)

    def ways_the_tester_could_see_behind_the_dsl(self):
        """Each place in the files the tester may read that brings in the code
        behind a step, as a file and what it imports, or an empty list."""
        return self.driver.ways_the_tester_could_see_behind_the_dsl()

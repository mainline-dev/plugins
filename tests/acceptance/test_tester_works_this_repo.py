"""Mainline story 76277FBD: the blind tester can work the plugins repo."""

from dsl.plugins_repo import PluginsRepoDSL
from dsl.scenario import Scenario


class TheBlindTesterCanWorkThePluginsRepo(PluginsRepoDSL, Scenario):
    def test_the_tester_writes_a_plugin_scenarios_test(self):
        self.start_plugins_story()

        self.run_tester_on_plugin_scenario("test_pay_by_card", "for missing behaviour")

        self.assertTrue(self.tester_changed_only_tests_and_the_dsl())
        self.assertEqual(self.step_the_failure_says_is_missing(), "pay_by_card")

    def test_the_cycle_reads_which_plugin_test_failed(self):
        self.start_plugins_story()
        self.run_tester_on_plugin_scenario("test_pay_by_card", "for missing behaviour")
        self.assertEqual(self.how_the_cycle_says_it_ended("test_pay_by_card"), "failed")

        self.build_plugin_scenario()

        self.assertEqual(self.how_the_cycle_says_it_ended("test_pay_by_card"), "passed")

    def test_the_cycle_knows_a_plugin_test_never_ran(self):
        for which in ("that does not compile", "that cannot load"):
            with self.subTest(which=which):
                self.start_plugins_story()

                self.run_tester_on_plugin_scenario("test_pay_by_card", which)

                self.assertEqual(self.how_the_cycle_says_it_ended("test_pay_by_card"), "never ran")

    def test_the_cycle_knows_a_plugin_test_was_skipped(self):
        self.start_plugins_story()
        self.run_tester_on_plugin_scenario("test_pay_by_card", "for missing behaviour")

        self.build_plugin_scenario(leaving_the_test="skipped")

        self.assertEqual(self.how_the_cycle_says_it_ended("test_pay_by_card"), "skipped")

    def test_the_tester_cant_see_how_the_dsl_does_its_work(self):
        self.assertEqual(self.ways_the_tester_could_see_behind_the_dsl(), [])

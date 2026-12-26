"""Mainline story: a developer installs the Mainline plugin in Grok and
connects over OAuth."""

from dsl.grok import GrokDSL
from dsl.scenario import Scenario


class ADeveloperInstallsTheMainlinePluginInGrok(GrokDSL, Scenario):
    def test_plugin_configures_mainline_mcp_on_install(self):
        self.install_plugin_in_grok()

        self.open_grok_mcp_settings()
        self.sign_in_to_mainline_with_oauth()

        self.assertTrue(self.grok_is_connected_to_mainline())
        self.assertTrue(self.tools_mainline_offers())
        self.assertCountEqual(self.mainline_tools_grok_lists(),
                              self.tools_mainline_offers())

    def test_plugin_skills_and_scripts_work_without_manual_path_setup(self):
        self.install_plugin_in_grok()

        self.run_machine_check_in_grok()
        self.assertTrue(self.grok_ran_the_plugins_own_script())
        self.assertTrue(self.script_grok_ran_did_its_work())

        self.start_story_cycle_in_grok()
        self.assertTrue(self.grok_ran_the_plugins_own_script())
        self.assertTrue(self.script_grok_ran_did_its_work())

    def test_cycle_commits_identify_grok_as_the_agent(self):
        self.install_plugin_in_grok()
        self.start_story_cycle_in_grok()

        self.commit_scenario_in_grok()

        agents = [trailer for trailer in self.grok_scenario_commit_trailers()
                  if trailer.startswith("Mainline-Agent:")]
        self.assertEqual(agents, ["Mainline-Agent: grok"])

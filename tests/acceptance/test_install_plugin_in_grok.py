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

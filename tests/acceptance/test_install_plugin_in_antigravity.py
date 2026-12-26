"""Mainline story: a developer installs the Mainline plugin in Antigravity and
connects over OAuth."""

from dsl.antigravity import AntigravityDSL
from dsl.scenario import Scenario


class ADeveloperInstallsTheMainlinePluginInAntigravity(AntigravityDSL, Scenario):
    def test_plugin_configures_mainline_mcp_on_install(self):
        self.install_plugin_in_antigravity()

        self.open_antigravity_mcp_settings()
        self.sign_in_to_mainline_with_oauth()

        self.assertTrue(self.antigravity_is_connected_to_mainline())
        self.assertTrue(self.tools_mainline_offers())
        self.assertCountEqual(self.mainline_tools_antigravity_lists(),
                              self.tools_mainline_offers())

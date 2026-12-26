"""Steps for a developer who uses the Mainline plugin in Grok. The plugin
is the real one from this repo. Grok and Mainline are stood in for:
Grok goes only by the files the plugin installs, and Mainline lets
nobody list its tools until they have signed in with OAuth."""


class GrokDSL:
    def install_plugin_in_grok(self):
        """The developer, whose Grok has no MCP servers yet, installs
        this repo's native Mainline plugin in it, and sets up nothing else."""
        self._grok_step("install_plugin_in_grok")()

    def open_grok_mcp_settings(self):
        """The developer opens the MCP settings in Grok, which show the
        servers it has been set up with."""
        self._grok_step("open_grok_mcp_settings")()

    def sign_in_to_mainline_with_oauth(self):
        """From the open MCP settings, the developer signs in to the Mainline
        server listed there, with OAuth. They type no URL, token or header, and
        the step adds none for them: what the plugin installed is all
        Grok has to go by."""
        self._grok_step("grok_sign_in_to_mainline_with_oauth")()

    def grok_is_connected_to_mainline(self):
        """Whether Grok now has a working MCP connection to Mainline,
        at Mainline's own address, authorised by the OAuth sign-in."""
        return self._grok_step("grok_is_connected_to_mainline")()

    def mainline_tools_grok_lists(self):
        """The names of the tools Grok lists for Mainline, as it got
        them over its connection, as a list. Empty when it lists none."""
        return self._grok_step("mainline_tools_grok_lists")()

    def tools_mainline_offers(self):
        """The names of the tools the stand-in for Mainline offers, asked of
        the stand-in itself and not of Grok, as a list."""
        return self._grok_step("grok_tools_mainline_offers")()

    def _grok_step(self, name):
        if not hasattr(self.driver, name):
            raise NotImplementedError(f"not built yet: driver.{name}")
        return getattr(self.driver, name)

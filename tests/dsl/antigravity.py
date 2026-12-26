"""Steps for a developer who uses the Mainline plugin in Antigravity. The plugin
is the real one from this repo. Antigravity and Mainline are stood in for:
Antigravity goes only by the files the plugin installs, and Mainline lets
nobody list its tools until they have signed in with OAuth."""


class AntigravityDSL:
    def install_plugin_in_antigravity(self):
        """The developer, whose Antigravity has no MCP servers yet, installs
        this repo's native Mainline plugin in it, and sets up nothing else."""
        self._antigravity_step("install_plugin_in_antigravity")()

    def open_antigravity_mcp_settings(self):
        """The developer opens the MCP settings in Antigravity, which show the
        servers it has been set up with."""
        self._antigravity_step("open_antigravity_mcp_settings")()

    def sign_in_to_mainline_with_oauth(self):
        """From the open MCP settings, the developer signs in to the Mainline
        server listed there, with OAuth. They type no URL, token or header, and
        the step adds none for them: what the plugin installed is all
        Antigravity has to go by."""
        self._antigravity_step("sign_in_to_mainline_with_oauth")()

    def antigravity_is_connected_to_mainline(self):
        """Whether Antigravity now has a working MCP connection to Mainline,
        at Mainline's own address, authorised by the OAuth sign-in."""
        return self._antigravity_step("antigravity_is_connected_to_mainline")()

    def mainline_tools_antigravity_lists(self):
        """The names of the tools Antigravity lists for Mainline, as it got
        them over its connection, as a list. Empty when it lists none."""
        return self._antigravity_step("mainline_tools_antigravity_lists")()

    def tools_mainline_offers(self):
        """The names of the tools the stand-in for Mainline offers, asked of
        the stand-in itself and not of Antigravity, as a list."""
        return self._antigravity_step("tools_mainline_offers")()

    def _antigravity_step(self, name):
        if not hasattr(self.driver, name):
            raise NotImplementedError(f"not built yet: driver.{name}")
        return getattr(self.driver, name)

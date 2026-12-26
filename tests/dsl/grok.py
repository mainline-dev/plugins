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

    def run_machine_check_in_grok(self):
        """The developer asks Grok for the plugin's machine check.
        Grok follows the installed skill for it, and runs the command
        the skill gives, as the skill gives it. The plugin's scripts are not
        on the PATH, and the step neither puts them there nor corrects the
        command."""
        self._grok_step("run_machine_check_in_grok")()

    def start_story_cycle_in_grok(self):
        """The developer has Grok start the cycle on a story, in a
        made-up shop's repo which has no copy of the plugin. Grok
        follows the installed skill for it, on the same terms as
        run_machine_check_in_grok."""
        self._grok_step("start_story_cycle_in_grok")()

    def grok_ran_the_plugins_own_script(self):
        """Whether the last thing asked of Grok had it run a script,
        and every plugin script it ran was the one inside the directory where
        Grok installed the plugin. False when it ran none, or ran one
        from the PATH, this repo's checkout or anywhere else."""
        return self._grok_step("grok_ran_the_plugins_own_script")()

    def script_grok_ran_did_its_work(self):
        """Whether the script Grok ran for the last thing asked of it
        was found and did that work: the machine check reported on this
        machine, whatever it found, or the cycle was started on the story."""
        return self._grok_step("script_grok_ran_did_its_work")()

    def commit_scenario_in_grok(self):
        """Grok takes a scenario of the story it has started through
        the installed plugin's cycle: the tester's test fails, Grok
        builds the scenario, and the cycle itself commits it. Git and the
        cycle are real. Grok runs the commands the installed skill
        gives, as it gives them, and the step adds nothing of its own to say
        which agent is at work. It fails if the cycle doesn't commit."""
        self._grok_step("commit_scenario_in_grok")()

    def grok_scenario_commit_trailers(self):
        """The trailers git reads at the end of the message of the commit the
        cycle made in commit_scenario_in_grok, each a whole line such
        as 'Name: value', as a list."""
        return self._grok_step("grok_scenario_commit_trailers")()

    def _grok_step(self, name):
        if not hasattr(self.driver, name):
            raise NotImplementedError(f"not built yet: driver.{name}")
        return getattr(self.driver, name)

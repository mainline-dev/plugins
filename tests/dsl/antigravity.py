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

    def run_machine_check_in_antigravity(self):
        """The developer asks Antigravity for the plugin's machine check.
        Antigravity follows the installed skill for it, and runs the command
        the skill gives, as the skill gives it. The plugin's scripts are not
        on the PATH, and the step neither puts them there nor corrects the
        command."""
        self._antigravity_step("run_machine_check_in_antigravity")()

    def start_story_cycle_in_antigravity(self):
        """The developer has Antigravity start the cycle on a story, in a
        made-up shop's repo which has no copy of the plugin. Antigravity
        follows the installed skill for it, on the same terms as
        run_machine_check_in_antigravity."""
        self._antigravity_step("start_story_cycle_in_antigravity")()

    def antigravity_ran_the_plugins_own_script(self):
        """Whether the last thing asked of Antigravity had it run a script,
        and every plugin script it ran was the one inside the directory where
        Antigravity installed the plugin. False when it ran none, or ran one
        from the PATH, this repo's checkout or anywhere else."""
        return self._antigravity_step("antigravity_ran_the_plugins_own_script")()

    def script_antigravity_ran_did_its_work(self):
        """Whether the script Antigravity ran for the last thing asked of it
        was found and did that work: the machine check reported on this
        machine, whatever it found, or the cycle was started on the story."""
        return self._antigravity_step("script_antigravity_ran_did_its_work")()

    def commit_scenario_in_antigravity(self):
        """Antigravity takes a scenario of the story it has started through
        the installed plugin's cycle: the tester's test fails, Antigravity
        builds the scenario, and the cycle itself commits it. Git and the
        cycle are real. Antigravity runs the commands the installed skill
        gives, as it gives them, and the step adds nothing of its own to say
        which agent is at work. It fails if the cycle doesn't commit."""
        self._antigravity_step("commit_scenario_in_antigravity")()

    def antigravity_scenario_commit_trailers(self):
        """The trailers git reads at the end of the message of the commit the
        cycle made in commit_scenario_in_antigravity, each a whole line such
        as 'Name: value', as a list."""
        return self._antigravity_step("antigravity_scenario_commit_trailers")()

    def _antigravity_step(self, name):
        if not hasattr(self.driver, name):
            raise NotImplementedError(f"not built yet: driver.{name}")
        return getattr(self.driver, name)

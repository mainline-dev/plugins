"""The Grok plugin README says what the plugin connects to and runs, as the
other plugins' READMEs do, so a developer can see what install with --trust
turns on. Its hook follows Grok's own tool names and payload."""

import json
import pathlib
import subprocess
import sys
import unittest

from drivers.shop import Shop

TOP = pathlib.Path(__file__).resolve().parent.parent
GROK = TOP / "plugins" / "grok" / "mainline"
README = GROK / "README.md"


class TheGrokPluginReadmeSaysWhatItRuns(unittest.TestCase):
    def test_the_readme_says_what_the_plugin_connects_to_and_runs(self):
        text = README.read_text()

        self.assertIn("## What it connects to and runs", text)
        self.assertIn("https://mainline.dev/mcp", text)
        self.assertIn("hook", text)
        self.assertIn("keychain", text)
        self.assertIn("Docker", text)
        self.assertIn("--trust", text)

    def test_the_hook_runs_the_cycle_as_grok(self):
        hooks = json.loads((GROK / "hooks" / "hooks.json").read_text())
        command = hooks["hooks"]["PreToolUse"][0]["hooks"][0]["command"]

        self.assertIn("mainline-cycle\" hook grok", command)


class TheGrokHook(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def run_hook(self, tool_name, wants, session_id="s-1", camel=True):
        if camel:
            payload = {
                "hookEventName": "pre_tool_use",
                "sessionId": session_id,
                "cwd": str(self.shop.checkout),
                "toolName": tool_name,
                "toolInput": wants,
            }
        else:
            payload = {
                "hook_event_name": "PreToolUse",
                "session_id": session_id,
                "cwd": str(self.shop.checkout),
                "tool_name": tool_name,
                "tool_input": wants,
            }
        ran = subprocess.run([sys.executable, str(self.shop.room / "bin" / "mainline-cycle"), "hook", "grok"],
                             input=json.dumps(payload), cwd=self.shop.checkout,
                             capture_output=True, text=True, check=True,
                             env=self.shop.around())
        said = json.loads(ran.stdout) if ran.stdout.strip() else {}
        named = said.get("hookSpecificOutput") or said
        return named.get("permissionDecision") or named.get("decision"), named

    def test_blocks_code_edits_before_red_and_test_edits_always(self):
        self.shop.start()
        path = str(self.shop.checkout / "engine" / "pay.txt")

        denied, named = self.run_hook("search_replace", {"path": path})
        self.assertEqual(denied, "deny")
        self.assertIn("coding agent", named.get("permissionDecisionReason") or named.get("reason", ""))

        self.shop.scenario_is_red("cards")

        allowed, _ = self.run_hook("write", {"path": str(self.shop.checkout / "engine" / "card.txt")})
        self.assertIsNone(allowed)

        denied_test, named = self.run_hook("StrReplace", {"path": str(self.shop.checkout / "checks" / "cash.sh")})
        self.assertEqual(denied_test, "deny")
        self.assertIn("tester", named.get("permissionDecisionReason") or named.get("reason", ""))

    def test_asks_before_developer_cycle_steps_in_grok_shell_tools(self):
        self.shop.start()

        asked, named = self.run_hook("run_terminal_command", {"command": "mainline-cycle drop"})
        self.assertEqual(asked, "ask")
        self.assertIn("Throw away", named.get("permissionDecisionReason") or named.get("reason", ""))

        asked_shell, _ = self.run_hook("Shell", {"command": "mainline-cycle drop"}, camel=False)
        self.assertEqual(asked_shell, "ask")

        left_alone, _ = self.run_hook("run_terminal_command", {"command": "mainline-cycle green"})
        self.assertIsNone(left_alone)

    def test_a_cycle_step_runs_unasked_and_a_joined_one_is_refused(self):
        self.shop.start()

        self.assertEqual(self.run_hook("run_terminal_command", {"command": f"{self.shop.cycle()} green"})[0], "allow")
        self.assertEqual(self.run_hook("run_terminal_command", {"command": f"{self.shop.cycle()} green | cat"})[0], "deny")
        self.assertIsNone(self.run_hook("run_terminal_command", {"command": "ls"})[0])
        self.assertEqual([call.get("left") for call in self.shop.calls()], [None, None, True])

    def test_names_session_on_grok_mainline_mcp_tool_calls(self):
        said, named = self.run_hook("mainline__get_story", {"story_id": "1"}, session_id="s-42")

        self.assertEqual(said, "allow")
        self.assertEqual(named.get("updatedInput"), {"story_id": "1", "agent_session": "s-42"})

    def test_leaves_other_mcp_servers_alone(self):
        said, _ = self.run_hook("github__create_issue", {"title": "hi"})

        self.assertIsNone(said)


if __name__ == "__main__":
    unittest.main()

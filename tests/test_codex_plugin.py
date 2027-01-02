"""Mainline story 609DC8FF, "My Codex agent builds a story with the blind
tester, as Claude Code does": the Codex plugin carries what the Claude Code
plugin does to work a story through the cycle and to check a machine, and its
hook sees every tool call Codex makes."""

import json
import pathlib
import unittest

TOP = pathlib.Path(__file__).resolve().parent.parent
CODEX = TOP / "plugins" / "codex" / "mainline"


class TheCodexPluginCarriesTheScripts(unittest.TestCase):
    def test_it_carries_the_cycle_the_launcher_and_the_machine_check_as_they_are(self):
        for name in ("mainline-cycle", "mainline-specialist", "mainline-machine-check"):
            with self.subTest(name=name):
                script = CODEX / "scripts" / name
                self.assertTrue(script.exists(), script)
                self.assertEqual(script.read_bytes(), (TOP / "bin" / name).read_bytes())
                self.assertTrue(script.stat().st_mode & 0o111)

    def test_its_hook_sees_every_tool_call_before_codex_makes_it(self):
        hooks = json.loads((CODEX / "hooks" / "hooks.json").read_text())["hooks"]

        self.assertEqual([each["matcher"] for each in hooks["PreToolUse"]], ["*"])
        self.assertIn("${PLUGIN_ROOT}/scripts/mainline-cycle", hooks["PreToolUse"][0]["hooks"][0]["command"])

    def test_codex_finds_its_hooks_beside_its_tools(self):
        # Codex 0.172 loads no hooks from a plugin described by a plugin.json at its top, and finds its tools' server in
        # .mcp.json only when .codex-plugin describes it. Seen with Codex's own hooks/list and mcp list.
        self.assertFalse((CODEX / "plugin.json").exists())
        self.assertEqual("mainline", json.loads((CODEX / ".codex-plugin" / "plugin.json").read_text())["name"])
        self.assertEqual("https://mainline.dev/mcp", json.loads((CODEX / ".mcp.json").read_text())["mcpServers"]["mainline"]["url"])


if __name__ == "__main__":
    unittest.main()

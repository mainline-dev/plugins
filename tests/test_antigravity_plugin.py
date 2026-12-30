"""Mainline story D4B0BEB9, "A developer installs the Mainline plugin in
Antigravity and connects over OAuth": the native Antigravity plugin ships
plugin.json, mcp_config.json, root-level hooks.json, assets, skills and
scripts, passes `agy plugin validate --strict` when agy is installed, and its
hook follows Antigravity's camelCase PreToolUse contract."""

import json
import pathlib
import shutil
import subprocess
import sys
import unittest

from drivers.shop import Shop

TOP = pathlib.Path(__file__).resolve().parent.parent
ANTIGRAVITY = TOP / "plugins" / "antigravity" / "mainline"
CYCLE = TOP / "bin" / "mainline-cycle"


class TheAntigravityPluginLayout(unittest.TestCase):
    def test_manifest_names_mainline_and_points_to_bundled_logo(self):
        manifest = json.loads((ANTIGRAVITY / "plugin.json").read_text())

        self.assertEqual(manifest["name"], "mainline")
        self.assertTrue(manifest.get("logo"))
        self.assertTrue((ANTIGRAVITY / manifest["logo"]).is_file())
        self.assertEqual(manifest["repository"], "https://github.com/mainline-dev/plugins")

    def test_mcp_config_points_to_mainline_streamable_http_without_tokens(self):
        config = json.loads((ANTIGRAVITY / "mcp_config.json").read_text())
        server = config["mcpServers"]["mainline"]

        self.assertEqual(server, {"url": "https://mainline.dev/mcp"})

    def test_hooks_live_at_plugin_root_and_run_the_bundled_cycle_hook(self):
        self.assertFalse((ANTIGRAVITY / "hooks" / "hooks.json").exists())
        hooks = json.loads((ANTIGRAVITY / "hooks.json").read_text())
        self.assertIn("mainline-cycle", hooks)
        pre = hooks["mainline-cycle"]["PreToolUse"]

        self.assertEqual([each["matcher"] for each in pre], ["*"])
        self.assertIn("./scripts/mainline-cycle hook antigravity", pre[0]["hooks"][0]["command"])

    def test_it_carries_the_shared_scripts_assets_and_skills(self):
        for name in ("mainline-cycle", "mainline-specialist", "mainline-machine-check"):
            with self.subTest(name=name):
                script = ANTIGRAVITY / "scripts" / name
                self.assertTrue(script.exists(), script)
                self.assertEqual(script.read_bytes(), (TOP / "bin" / name).read_bytes())
                self.assertTrue(script.stat().st_mode & 0o111)
        self.assertTrue((ANTIGRAVITY / "assets" / "icon.png").is_file())
        self.assertTrue((ANTIGRAVITY / "skills" / "work-a-story" / "SKILL.md").is_file())

    def test_agy_plugin_validate_strict_passes_when_agy_is_available(self):
        agy = shutil.which("agy")
        if not agy:
            return
        ran = subprocess.run([agy, "plugin", "validate", str(ANTIGRAVITY), "--strict"],
                             capture_output=True, text=True, check=False)
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)

    def test_skills_tell_antigravity_how_to_find_bundled_scripts_without_path(self):
        for skill, script in (("check-machine", "mainline-machine-check"),
                              ("work-with-specialists", "mainline-cycle")):
            with self.subTest(skill=skill):
                skill_file = ANTIGRAVITY / "skills" / skill / "SKILL.md"
                text = skill_file.read_text()
                self.assertIn("Antigravity", text)
                self.assertIn(f"../../scripts/{script}", text)
                resolved = (skill_file.parent / f"../../scripts/{script}").resolve()
                self.assertEqual(resolved, (ANTIGRAVITY / "scripts" / script).resolve())
                self.assertTrue(resolved.is_file())
                self.assertTrue(resolved.stat().st_mode & 0o111)


class TheAntigravityHook(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def run_hook(self, tool_name, args, conversation_id="conv-1", inside="."):
        payload = {
            "hookEventName": "PreToolUse",
            "conversationId": conversation_id,
            "cwd": str(self.shop.checkout / inside),
            "transcriptPath": "/sessions/conv-1.jsonl",
            "toolCall": {"id": "toolu_01", "name": tool_name, "args": args},
        }
        ran = subprocess.run([sys.executable, str(self.shop.room / "bin" / "mainline-cycle"), "hook", "antigravity"],
                             input=json.dumps(payload), cwd=self.shop.checkout / inside,
                             capture_output=True, text=True, check=True,
                             env=self.shop.around())
        return json.loads(ran.stdout) if ran.stdout.strip() else {}

    def test_blocks_code_edits_before_red_and_test_edits_always(self):
        self.shop.start()

        denied_code = self.run_hook("edit_file", {"Path": str(self.shop.checkout / "engine" / "pay.txt")})
        self.assertEqual(denied_code.get("decision"), "deny")
        self.assertIn("coding agent", denied_code.get("reason", ""))

        self.shop.scenario_is_red("cards")

        allowed_code = self.run_hook("write_file", {"Path": str(self.shop.checkout / "engine" / "card.txt")})
        self.assertEqual(allowed_code, {})

        denied_test = self.run_hook("edit_file", {"Path": str(self.shop.checkout / "checks" / "cash.sh")})
        self.assertEqual(denied_test.get("decision"), "deny")
        self.assertIn("tester", denied_test.get("reason", ""))

    def test_asks_before_developer_cycle_steps_in_run_command(self):
        self.shop.start()

        asked = self.run_hook("run_command", {"CommandLine": "mainline-cycle drop"})
        self.assertEqual(asked.get("decision"), "ask")
        self.assertIn("Throw away", asked.get("reason", ""))

        left_alone = self.run_hook("run_command", {"CommandLine": "mainline-cycle green"})
        self.assertEqual(left_alone, {})

    def test_a_cycle_step_runs_unasked_and_a_joined_one_is_refused(self):
        self.shop.start()

        self.assertEqual(self.run_hook("run_command", {"CommandLine": f"{self.shop.cycle()} green"}).get("decision"), "allow")
        self.assertEqual(self.run_hook("run_command", {"CommandLine": f"{self.shop.cycle()} green | cat"}).get("decision"), "deny")
        self.assertEqual(self.run_hook("run_command", {"CommandLine": "ls"}), {})
        self.assertEqual([call.get("left") for call in self.shop.calls()], [None, None, True])

    def test_names_session_and_machine_on_mainline_mcp_tool_calls(self):
        self.shop.machine_name_is_set_to("desk")
        said = self.run_hook("call_mcp_tool", {
            "ServerName": "mainline",
            "ToolName": "get_story",
            "Arguments": {"story_id": "1", "agent_machine": "spoofed"},
        }, conversation_id="conv-42")

        self.assertEqual(said.get("decision"), "allow")
        self.assertEqual(said.get("overwrite"), {
            "Arguments": {"story_id": "1", "agent_session": "conv-42", "agent_machine": "desk"},
        })

    def test_asks_before_a_yes_is_passed_on_to_mainline(self):
        said = self.run_hook("call_mcp_tool", {"ServerName": "mainline", "ToolName": "agree_suite_command",
                                               "Arguments": {"story_id": "1", "command": "bin/test"}},
                             conversation_id="conv-42")

        self.assertEqual(said.get("decision"), "ask")
        self.assertIn("bin/test", said.get("reason", ""))

    def test_leaves_other_mcp_servers_alone(self):
        said = self.run_hook("call_mcp_tool", {
            "ServerName": "github",
            "ToolName": "create_issue",
            "Arguments": {"title": "hi"},
        }, conversation_id="conv-42")

        self.assertEqual(said, {})


class AntigravityCycleCommits(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_both_commits_record_antigravity_in_mainline_agent_trailer(self):
        self.shop.suite_is_loud("junit")
        self.shop.in_antigravity()
        self.assertEqual(self.shop.start(reports=True), 0, self.shop.output)
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.agent_adds("cards")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.assertEqual(self.shop.commits(), [
            f"[ABC12345] test for take cards\n\nMainline-Agent: antigravity\nMainline-Tester-Run: {run}",
            "[ABC12345] take cards\n\nMainline-Agent: antigravity",
        ])

    def test_antigravity_conversation_id_alone_also_identifies_antigravity(self):
        self.shop.suite_is_loud("junit")
        self.shop.surroundings["ANTIGRAVITY_CONVERSATION_ID"] = "conv-123"
        self.assertEqual(self.shop.start(reports=True), 0, self.shop.output)
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.agent_adds("cards")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.assertEqual(self.shop.commits(), [
            f"[ABC12345] test for take cards\n\nMainline-Agent: antigravity\nMainline-Tester-Run: {run}",
            "[ABC12345] take cards\n\nMainline-Agent: antigravity",
        ])

    def test_explicit_mainline_agent_overrides_antigravity_detection(self):
        self.shop.suite_is_loud("junit")
        self.shop.in_antigravity()
        self.shop.main_agent_is("custom-agent")
        self.assertEqual(self.shop.start(reports=True), 0, self.shop.output)
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.agent_adds("cards")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.assertEqual(self.shop.commits(), [
            f"[ABC12345] test for take cards\n\nMainline-Agent: custom-agent\nMainline-Tester-Run: {run}",
            "[ABC12345] take cards\n\nMainline-Agent: custom-agent",
        ])


if __name__ == "__main__":
    unittest.main()

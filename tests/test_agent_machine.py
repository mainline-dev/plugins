"""Mainline story 02E511B1: a person can see which machine each of their
coding agents is on. The plugin's hook names the machine in each call to one
of Mainline's own tools, and only once the person turns that on, with
MAINLINE_MACHINE_NAME."""

import subprocess
import unittest

from drivers.shop import Shop


class AnAgentsMachineIsNamedOnlyWhenAsked(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def machine_named(self, setting):
        self.shop.machine_name_is_set_to(setting)
        self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_story", session="s-1", story_id="1")
        self.assertEqual(self.shop.sent_on["agent_session"], "s-1")
        return self.shop.sent_on.get("agent_machine", "none named")

    def test_on_names_the_computer_by_its_short_name(self):
        short = subprocess.run(["uname", "-n"], capture_output=True, text=True, check=True).stdout.strip().split(".")[0]

        for setting in ("on", "ON", " on "):
            with self.subTest(setting=setting):
                self.assertEqual(self.machine_named(setting), short)

    def test_any_other_words_are_the_name(self):
        self.assertEqual(self.machine_named(" the desk by the window "), "the desk by the window")

    def test_nothing_is_named_when_it_is_off_blank_or_not_set(self):
        for setting in (None, "", "  ", "off", "Off"):
            with self.subTest(setting=setting):
                self.assertEqual(self.machine_named(setting), "none named")

    def test_only_a_plain_name_is_sent(self):
        for setting in ("Zoë's desk_2.b-1", "x" * 63):
            with self.subTest(setting=setting):
                self.assertEqual(self.machine_named(setting), setting)
        for setting in ("<b>desk</b>", "https://example.com/desk", "desk\nby the window", "desk\u202ewodniw", "desk\u200b",
                        "$(id)", "...", "x" * 64):
            with self.subTest(setting=setting):
                self.assertEqual(self.machine_named(setting), "none named")

    def test_no_hidden_character_is_sent_though_it_counts_as_a_letter_or_an_accent(self):
        for hidden in (0x115F, 0x1160, 0x3164, 0xFFA0, 0x034F, 0x17B4, 0xFE0F, 0xE0100):
            with self.subTest(hidden=f"U+{hidden:04X}"):
                self.assertEqual(self.machine_named(f"desk{chr(hidden)}top"), "none named")
        self.assertEqual(self.machine_named("desk" + "\u0301" * 40), "none named")

    def test_a_letter_typed_apart_from_its_accent_is_sent_as_one(self):
        self.assertEqual(self.machine_named("Zoe\u0308"), "Zo\u00eb")

    def test_a_name_the_agent_gives_itself_is_taken_out(self):
        for setting, named in ((None, {}), ("desk", {"agent_machine": "desk"})):
            with self.subTest(setting=setting):
                self.shop.machine_name_is_set_to(setting)
                self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_story", session="s-1", story_id="1",
                                           agent_machine="made up")

                self.assertEqual(self.shop.sent_on, {"story_id": "1", "agent_session": "s-1", **named})

    def test_a_codex_call_names_the_machine_too(self):
        self.shop.machine_name_is_set_to("the desk by the window")
        self.shop.codex_tries("mcp__mainline__get_story", story_id="1")

        self.assertEqual(self.shop.sent_on,
                         {"story_id": "1", "agent_session": "one", "agent_machine": "the desk by the window"})

    def test_another_servers_tool_is_never_told(self):
        self.shop.machine_name_is_set_to("on")

        self.assertIsNone(self.shop.main_agent_tries("mcp__github__create_issue", session="s-1", title="x"))
        self.assertIsNone(self.shop.sent_on)


if __name__ == "__main__":
    unittest.main()

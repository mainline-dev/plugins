"""Mainline story 6D9D55E0: each coding agent's session shows as its own agent
on the map's agents band. Mainline can't tell two sessions of one app apart,
so in Claude Code and in Codex the plugin's hook names the session in each
call to one of Mainline's own tools. Each sends a changed call only once the
hook approves it, so the hook approves Mainline's own tools."""

import unittest

from drivers.shop import Shop


class EachSessionIsItsOwnAgent(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_a_call_to_mainline_names_the_session_it_comes_from(self):
        said = self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_story", session="s-1", story_id="1")

        self.assertEqual(said, "allow")
        self.assertEqual(self.shop.sent_on, {"story_id": "1", "agent_session": "s-1"})

    def test_mainline_set_up_without_the_plugin_is_named_too(self):
        self.shop.main_agent_tries("mcp__mainline__record_run", session="s-2", story_id="1", outcome="green")

        self.assertEqual(self.shop.sent_on, {"story_id": "1", "outcome": "green", "agent_session": "s-2"})

    def test_mainline_connected_on_claude_ai_is_named_too(self):
        said = self.shop.main_agent_tries("mcp__Mainline__get_story", session="s-1", story_id="1")

        self.assertEqual(said, "allow")
        self.assertEqual(self.shop.sent_on, {"story_id": "1", "agent_session": "s-1"})

    def test_a_question_asked_through_the_connector_can_be_waited_on(self):
        self.shop.main_agent_tries("mcp__Mainline__wait_for_person", session="s-1", story_id="1", reason="Which?")

        self.assertIn("agent_wait_key", self.shop.sent_on or {})

    def test_a_server_whose_name_only_holds_mainlines_is_left_as_it_is(self):
        for server in ("Mainline_Tools", "notMainline", "MAINLINE"):
            with self.subTest(server):
                self.assertIsNone(self.shop.main_agent_tries(f"mcp__{server}__get_story", session="s-1", story_id="1"))

    def test_two_sessions_name_themselves_apart(self):
        self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_map", session="s-1", map_id="m")
        first = self.shop.sent_on["agent_session"]
        self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_map", session="s-2", map_id="m")

        self.assertNotEqual(first, self.shop.sent_on["agent_session"])

    def test_another_servers_tool_is_left_as_it_is(self):
        self.assertIsNone(self.shop.main_agent_tries("mcp__github__create_issue", session="s-1", title="x"))
        self.assertIsNone(self.shop.sent_on)

    def test_a_call_with_no_session_is_left_as_it_is(self):
        self.assertIsNone(self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_story", session=None,
                                                     story_id="1"))
        self.assertIsNone(self.shop.sent_on)

    def test_a_codex_call_to_mainline_names_its_session_too(self):
        said = self.shop.codex_tries("mcp__mainline__get_story", story_id="1")

        self.assertEqual(said, "allow")
        self.assertEqual(self.shop.sent_on, {"story_id": "1", "agent_session": "one"})

    def test_another_servers_tool_in_codex_is_left_as_it_is(self):
        self.assertIsNone(self.shop.codex_tries("mcp__github__create_issue", title="x"))
        self.assertIsNone(self.shop.sent_on)


if __name__ == "__main__":
    unittest.main()

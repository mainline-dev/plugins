"""What the main agent does while a story is worked is written down: each tool
call, what it was on and when. It stays in the repository's .git folder."""

import time
import unittest

from drivers.shop import Shop


class WhatTheMainAgentDoes(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_each_call_says_the_tool_the_file_and_the_time(self):
        self.shop.start()
        before = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        self.assertIsNone(self.shop.reads("engine/pay.txt"))

        call, = self.shop.calls()
        self.assertEqual((call["tool"], call["on"]), ("Read", "engine/pay.txt"))
        self.assertTrue(before <= call["at"] <= time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))

    def test_a_shell_command_is_kept_since_it_can_read_files_too(self):
        self.shop.start()

        self.shop.runs_in_the_shell("cat engine/pay.txt")

        self.assertEqual(self.shop.calls()[0]["on"], "cat engine/pay.txt")

    def test_a_file_elsewhere_is_named_in_full(self):
        self.shop.start()

        self.shop.main_agent_tries("Read", file_path="/elsewhere/notes.txt")

        self.assertEqual(self.shop.calls()[0]["on"], "/elsewhere/notes.txt")

    def test_a_call_on_no_file_is_still_written_down(self):
        self.shop.start()

        self.shop.main_agent_tries("mcp__plugin_mainline_mainline__get_job", story_id="1")

        self.assertEqual([(call["tool"], call["on"]) for call in self.shop.calls()],
                         [("mcp__plugin_mainline_mainline__get_job", None)])

    def test_a_blocked_edit_is_written_down(self):
        self.shop.start()

        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")

        self.assertEqual(self.shop.calls()[0]["on"], "engine/pay.txt")

    def test_each_call_says_the_scenario_and_the_session(self):
        self.shop.start()
        self.shop.reads("engine/pay.txt")
        self.shop.scenario_is_red("cards", "Pay by card")
        self.shop.reads("engine/pay.txt")

        self.assertEqual([call["scenario"] for call in self.shop.calls()], [None, "Pay by card"])
        self.assertEqual({call["session"] for call in self.shop.calls()}, {"/sessions/one.jsonl"})

    def test_work_by_hand_after_the_cycle_stops_still_counts(self):
        self.shop.start()
        self.shop.stop()

        self.assertIsNone(self.shop.edits("engine/pay.txt"))

        self.assertEqual(len(self.shop.calls()), 1)

    def test_starting_the_story_again_adds_to_what_is_there(self):
        self.shop.start()
        self.shop.reads("engine/pay.txt")
        self.shop.stop()
        self.shop.start()
        self.shop.reads("engine/pay.txt")

        self.assertEqual(len(self.shop.calls()), 2)

    def test_it_ends_when_the_story_is_ready_for_its_walkthrough(self):
        self.shop.start()
        self.shop.stop()

        self.shop.says_it_is_ready_for_its_walkthrough()
        self.shop.reads("engine/pay.txt")

        self.assertEqual(len(self.shop.calls()), 1)

    def test_nothing_is_written_down_before_a_story_starts(self):
        self.assertIsNone(self.shop.reads("engine/pay.txt"))

        self.assertEqual(self.shop.calls(), [])


if __name__ == "__main__":
    unittest.main()

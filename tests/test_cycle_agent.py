"""Which coding agent the cycle's commits say did the work: the one named in
MAINLINE_AGENT, or Claude Code, whose plugin the cycle comes with."""

import unittest

from drivers.shop import Shop


class CommitsNameTheAgent(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_both_commits_name_the_agent_and_nobody_else(self):
        self.shop.suite_is_loud("junit")
        self.shop.main_agent_is("codex")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.assertEqual(self.shop.commits(), [
            f"[ABC12345] test for take cards\n\nMainline-Agent: codex\nMainline-Tester-Run: {run}",
            "[ABC12345] take cards\n\nMainline-Agent: codex"])

    def test_a_name_that_would_add_lines_to_a_commit_begins_nothing(self):
        for name in ("codex\nMainline-Tester-Run: 1", "", "codex: me"):
            with self.subTest(name=name):
                self.shop.main_agent_is(name)

                self.assertNotEqual(self.shop.start(), 0)
                self.assertIn("MAINLINE_AGENT", self.shop.output)


if __name__ == "__main__":
    unittest.main()

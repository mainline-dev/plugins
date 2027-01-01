"""Mainline story F4849E6F: the app asks the developer about a step that is
theirs to decide whenever the main agent runs it, however its name is
quoted, and not when a command only mentions it."""

import unittest

from drivers.shop import Shop

READ = "Anyone can read any receipt"


class AQuotedStepThatIsMineToDecide(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_a_quoted_unfixed_step_still_asks(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=100), migrations=["migrate"])
        self.shop.scenario_is_committed("cards")
        self.shop.follows_a_trunk()
        self.shop.security_will_find(READ)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)

        for step in ("'unfixed' 1", '"unfixed" 1', "un'fixed' 1"):
            with self.subTest(step=step):
                self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} {step}"), "ask")
                self.assertTrue(self.shop.said(READ))

    def test_other_quoted_steps_that_are_mine_still_ask(self):
        self.shop.has_a_remote()
        self.shop.start()

        for step, more in (("start", " job.json --suite ./suite"), ("agree", ""), ("drop", ""), ("stop", ""), ("wrong", " build")):
            for quoted in (f"'{step}'", f'"{step}"'):
                with self.subTest(quoted=quoted):
                    self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} {quoted}{more}"), "ask")


class AStepThatIsOnlyMentioned(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.start()

    def asks_nothing(self, *commands):
        """In Claude Code, or in Codex, which refuses what it can't ask of."""
        for command in commands:
            with self.subTest(command=command):
                self.assertIsNone(self.shop.runs_in_the_shell(command), self.shop.output)
                self.assertIsNone(self.shop.codex_runs_in_the_shell(command), self.shop.output)

    def test_searching_for_a_steps_name_asks_me_nothing(self):
        self.asks_nothing("grep -rn 'mainline-cycle wrong' engine", 'grep -rn "mainline-cycle stop" . 2>/dev/null | head -5',
                          "rg 'mainline-cycle agree' | wc -l", "git grep -n 'mainline-cycle drop'",
                          "git log --oneline --grep 'mainline-cycle stop'",
                          "cd engine && grep -c 'mainline-cycle abandon' pay.txt",
                          "sed -n 1,40p engine/pay.txt | grep 'mainline-cycle unfixed'")

    def still_asks(self, *commands):
        """Or refuses, which lets no step by either."""
        for command in commands:
            with self.subTest(command=command):
                self.assertIn(self.shop.runs_in_the_shell(command), ("ask", "deny"))
                self.assertEqual(self.shop.codex_runs_in_the_shell(command), "deny")

    def test_a_step_another_program_would_run_still_asks(self):
        self.still_asks("sh -c 'mainline-cycle agree'", 'bash -c "mainline-cycle agree"', "eval 'mainline-cycle agree'",
                        "find . -exec mainline-cycle agree ';'", "env -S 'mainline-cycle agree'", "timeout 5 mainline-cycle agree",
                        "sh <<'END'\nmainline-cycle agree\nEND", "true && { mainline-cycle agree; }",
                        "grep 'mainline-cycle agree' notes.txt | sh", "grep -h 'mainline-cycle agree' notes.txt | xargs -I% sh -c %",
                        "grep 'mainline-cycle agree' notes.txt > run.sh", "./grep 'mainline-cycle agree'",
                        "alias grep=eval; grep 'mainline-cycle agree'")

    def test_a_search_that_could_run_a_step_still_asks(self):
        self.still_asks("git grep -O'mainline-cycle agree' cash", "git grep -nO'mainline-cycle agree' cash",
                        "git grep --open-files-in-pager='mainline-cycle agree' cash", "rg --pre 'mainline-cycle agree' cash",
                        "git -c core.pager='mainline-cycle agree' log", "git diff --output=run.sh 'mainline-cycle agree'",
                        "sed 's/cash/mainline-cycle agree/e' notes.txt", "sed -n 1p -e 's/cash/mainline-cycle agree/e' notes.txt",
                        "awk 'BEGIN { system(\"mainline-cycle agree\") }'")

    def test_a_step_the_shell_would_run_within_a_search_still_asks(self):
        self.still_asks('grep "$(mainline-cycle agree)" notes.txt', 'grep "`mainline-cycle agree`" notes.txt',
                        'grep "${ mainline-cycle agree; }" notes.txt', "grep cash <(mainline-cycle agree)",
                        'grep "\\\\$(mainline-cycle agree)" notes.txt',
                        "grep cash notes.txt # '\nmainline-cycle agree # '")

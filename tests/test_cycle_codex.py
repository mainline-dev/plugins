"""Mainline story 609DC8FF, "My Codex agent builds a story with the blind
tester, as Claude Code does": the cycle holds Codex to the same rules as
Claude Code. Codex changes files with patches, which the Codex plugin's hook
reads, and Codex asks the developer only as its own rules say, which the
cycle puts in place."""

import unittest

from drivers.shop import Shop


class CodexWorksAStoryThroughTheCycle(unittest.TestCase):
    """Scenario: Codex works a story through the cycle."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.in_codex()
        self.shop.suite_is_loud("junit")
        self.shop.start()
        self.shop.start(reports=True)

    def test_codex_cant_change_the_code_before_the_testers_test_fails(self):
        self.assertEqual(self.shop.codex_edits("engine/pay.txt"), "deny")
        self.assertTrue(self.shop.said("coding agent"))

    def test_codex_cant_change_the_tests(self):
        self.shop.scenario_is_red("cards")

        self.assertEqual(self.shop.codex_edits("checks/cash.sh"), "deny")
        self.assertTrue(self.shop.said("tester"))

    def test_codex_changes_the_code_once_the_testers_test_fails(self):
        self.shop.scenario_is_red("cards")

        self.assertIsNone(self.shop.codex_edits("engine/pay.txt"))
        self.assertIsNone(self.shop.codex_patches(("engine/card.txt", "added"), ("engine/old.txt", "deleted")))

    def test_one_change_to_the_tests_stops_the_whole_patch(self):
        self.shop.scenario_is_red("cards")

        for change in (("checks/card.sh", "added"), ("checks/cash.sh", "deleted"),
                       ("engine/pay.txt", "moved to checks/pay.sh")):
            with self.subTest(change=change):
                self.assertEqual(self.shop.codex_patches(("engine/pay.txt", "updated"), change), "deny")

    def test_a_patch_is_read_from_the_folder_codex_is_in(self):
        self.assertEqual(self.shop.codex_patches(("pay.txt", "updated"), inside="engine"), "deny")

    def test_each_commit_says_codex_did_the_work(self):
        self.shop.scenario_is_red("cards")
        run = self.shop.tester_run()
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)

        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.assertEqual(self.shop.commits(), [
            f"[ABC12345] test for take cards\n\nMainline-Agent: codex\nMainline-Tester-Run: {run}",
            "[ABC12345] take cards\n\nMainline-Agent: codex"])


class CodexCantCommitAChangeToAnAcceptanceTest(unittest.TestCase):
    """Scenario: Codex can't commit a change to an acceptance test."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.in_codex()
        self.shop.start()
        self.shop.start()

    def test_a_commit_of_a_test_the_tester_didnt_change_is_refused(self):
        self.shop.scenario_is_red("cards")

        self.assertNotEqual(self.shop.commits_by_hand("loosen the check", {"checks/cash.sh": "true\n"}), 0)
        self.assertTrue(self.shop.said("checks/cash.sh"))


class CodexStopsToAskWhatClaudeCodeStopsToAsk(unittest.TestCase):
    """Scenario: Codex stops to ask what Claude Code stops to ask."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.in_codex()

    def test_the_first_start_in_codex_gives_codex_its_rules_and_goes_no_further(self):
        self.assertNotEqual(self.shop.start(), 0)
        self.assertIsNotNone(self.shop.codex_rules())
        self.assertTrue(self.shop.said("Codex"))
        self.assertEqual(self.shop.changed(), [])

    def test_once_codex_has_its_rules_the_story_starts(self):
        self.shop.start()

        self.assertEqual(self.shop.start(), 0, self.shop.output)

    def test_codex_asks_before_each_step_that_is_the_developers(self):
        self.shop.start()

        for step in ("start job.json --suite ./suite", "built", "agree", "drop", "stop", "wrong test", "wrong gone"):
            self.assertTrue(self.shop.codex_asks_before(f"{self.shop.cycle()} {step}"), step)
            self.assertTrue(self.shop.codex_asks_before(f"mainline-cycle {step}"), step)

    def test_codex_runs_the_other_steps_without_asking(self):
        self.shop.start()

        for step in ("red job.json", "green", "commit --message 'take cards'", "update job.json"):
            self.assertFalse(self.shop.codex_asks_before(f"{self.shop.cycle()} {step}"), step)

    def test_codex_rebases_onto_trunk_outside_its_sandbox_without_asking(self):
        self.shop.start()

        self.assertIs(self.shop.codex_asks_before(f"{self.shop.cycle()} rebase"), False)

    def test_codex_pushes_the_story_outside_its_sandbox_without_asking(self):
        self.shop.start()

        self.assertIs(self.shop.codex_asks_before(f"{self.shop.cycle()} push"), False)

    def test_codex_asks_before_the_migration_once_the_build_needs_one(self):
        self.shop.start()
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, migrations=["migrate"])
        self.shop.scenario_is_red("cards")
        self.shop.write("migrate/001.sql", "create table cards")
        self.shop.built()

        self.assertTrue(self.shop.said("agree"))
        self.assertTrue(self.shop.codex_asks_before(f"{self.shop.cycle()} agree"))

    def test_the_hook_leaves_the_asking_to_codex(self):
        self.shop.start()
        self.shop.start()

        self.assertIsNone(self.shop.codex_runs_in_the_shell(f"{self.shop.cycle()} agree"))
        self.assertIsNone(self.shop.codex_runs_in_the_shell(f"{self.shop.cycle()} start job.json --suite 'make test'"))

    def test_a_step_of_the_developers_codexs_rules_cant_see_is_blocked(self):
        self.shop.start()
        self.shop.start()

        for command in (f'"{self.shop.cycle()}" agree', f"'{self.shop.cycle()}' drop",
                        f"cd engine && {self.shop.cycle()} agree", f"{self.shop.cycle()} drop; true",
                        f"sh -c '{self.shop.cycle()} stop'"):
            with self.subTest(command=command):
                self.assertFalse(self.shop.codex_asks_before(command))
                self.assertEqual(self.shop.codex_runs_in_the_shell(command), "deny")
                self.assertTrue(self.shop.said("plain command"))

    def test_rules_changed_since_are_put_back(self):
        self.shop.start()
        rules = self.shop.codex_rules()
        (self.shop.room / "codex" / "rules" / "mainline.rules").write_text(rules.replace("prompt", "allow"))

        self.assertNotEqual(self.shop.start(), 0)
        self.assertEqual(self.shop.codex_rules(), rules)

    def test_claude_code_gets_no_codex_rules(self):
        self.shop.surroundings.pop("CODEX_THREAD_ID")

        self.assertEqual(self.shop.start(), 0, self.shop.output)
        self.assertIsNone(self.shop.codex_rules())



class CodexGoesOnWhereClaudeCodeDoes(unittest.TestCase):
    """A step that needs no answer from the developer has a way to run in
    Codex, whose rules ask before the plain one. The cycle checks for itself
    that no answer is needed."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.in_codex()
        self.shop.start()
        self.suite = "--suite ./suite --reports 'reports/*.xml' --migrations migrate"

    def start_of(self, **more):
        return f"{self.shop.cycle()} start {self.shop.job_naming_the_suite('./suite', 'reports/*.xml', **more)} {self.suite}"

    def test_a_start_that_needs_no_yes_runs_without_one(self):
        self.shop.developer_has_let_a_story_start(migrations=["migrate"])
        asked, ran = self.shop.app_asks_before(self.start_of(confirm_first=False), codex=True)

        self.assertFalse(asked)
        self.assertEqual(self.shop.runs_the_command(ran), 0, self.shop.output)

    def test_a_start_that_needs_a_yes_is_left_to_codexs_rules(self):
        self.assertIsNone(self.shop.codex_runs_in_the_shell(self.start_of(confirm_first=True)))
        self.assertTrue(self.shop.codex_asks_before(self.start_of(confirm_first=True)))

    def test_the_way_round_is_refused_to_a_step_that_needs_a_yes(self):
        start = self.start_of(confirm_first=True).replace(" start ", " unasked start ")
        self.assertNotEqual(self.shop.runs_the_command(start), 0)
        self.assertTrue(self.shop.said("developer"))
        self.assertIsNone(self.shop.codex_runs_in_the_shell("ls"))

        self.assertEqual(self.shop.start(), 0, self.shop.output)
        for step in ("stop", "drop", "agree"):
            with self.subTest(step=step):
                self.assertNotEqual(self.shop.runs_the_command(f"{self.shop.cycle()} unasked {step}"), 0)


if __name__ == "__main__":
    unittest.main()

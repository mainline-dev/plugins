"""Mainline story A271D3C8: my agent works every play through one cycle, and
I'm not asked to allow its steps. On a play with no tester the main agent
writes each test itself, and the cycle sees it fail. The plugin's hook allows
the cycle's own steps, each run alone, and leaves every other command to the
developer's app."""

import json
import unittest

from drivers.shop import Shop

REPORTS = "reports/*.xml"


class OnAPlayWithNoTester(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.play_has("builder")

    def test_the_main_agent_works_a_scenario_through_the_cycle(self):
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.assertIsNone(self.shop.edits("checks/cards.sh"))
        self.shop.writes_a_test_for("cards")
        self.assertEqual(self.shop.sees_its_test_fail(), 0, self.shop.output)
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)

        commit, = self.shop.all_commits()
        self.assertEqual(sorted(self.shop.git("show", "--name-only", "--format=", commit).split()),
                         ["checks/cards.sh", "engine/pay.txt"])
        self.assertEqual(self.shop.runs("tester"), [])

    def test_a_job_made_for_another_specialist_or_story_doesnt_begin_it(self):
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        for parts in ({"pass_for": "tester"}, {"of_story": "2"}):
            with self.subTest(parts=parts):
                self.assertNotEqual(self.shop.tries_the_default_play_with(self.shop.own_job(**parts)), 0)
                self.shop.where()
                self.assertIsNone(self.shop.step_it_is_on())

    def test_a_job_that_names_another_story_than_its_pass_doesnt_begin_it(self):
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        self.assertNotEqual(self.shop.tries_the_default_play_with(self.shop.own_job(story="DEF67890")), 0)
        self.shop.where()
        self.assertIsNone(self.shop.step_it_is_on())

    def test_a_job_mainline_doesnt_know_doesnt_begin_it(self):
        self.shop.mainline_will_answer(401, error="unauthorized")
        self.assertNotEqual(self.shop.tries_the_default_play_with(self.shop.own_job()), 0)

        self.shop.mainline_is_not_there()
        self.assertNotEqual(self.shop.tries_the_default_play_with(self.shop.own_job()), 0)
        self.shop.where()
        self.assertIsNone(self.shop.step_it_is_on())

    def test_nothing_is_committed_before_the_test_was_seen_to_fail(self):
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertNotEqual(self.shop.sees_its_test_fail(), 0)

        self.assertNotEqual(self.shop.built(), 0)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_a_passing_test_can_be_put_right_and_run_again(self):
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cash")
        self.shop.write("checks/cards.sh", "true\n")
        self.assertNotEqual(self.shop.sees_its_test_fail(), 0)
        self.assertIsNone(self.shop.edits("checks/cards.sh"))

        self.shop.writes_a_test_for("cards")

        self.assertEqual(self.shop.sees_its_test_fail(), 0, self.shop.output)

    def test_an_older_test_the_agent_broke_is_no_failing_test_of_the_scenarios(self):
        self.shop.starts_on_the_default_play()
        self.shop.write("engine/pay.txt", "takes nothing\n")

        self.assertNotEqual(self.shop.sees_its_test_fail(), 0)
        self.assertNotEqual(self.shop.built(), 0)

    def test_with_no_new_test_there_is_nothing_to_see_fail(self):
        self.shop.starts_on_the_default_play()

        self.assertNotEqual(self.shop.sees_its_test_fail(), 0)

    def test_a_scenario_in_hand_is_finished_before_the_next(self):
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        self.shop.sees_its_test_fail()

        self.assertNotEqual(self.shop.sees_its_test_fail("Pay by coins"), 0)

    def test_an_older_test_the_build_breaks_still_waits_for_the_developer(self):
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        self.shop.sees_its_test_fail()
        self.shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.shop.where()
        self.assertEqual(self.shop.step_it_is_on(), "conflict")

    # A step my team has wait still waits.

    def test_a_migration_waits_for_the_developer(self):
        self.shop.starts_on_the_default_play(migrations=["engine/migrations"])
        self.shop.writes_a_test_for("cards")
        self.shop.sees_its_test_fail()
        runs = self.shop.suite_runs()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.shop.write("engine/migrations/001_cards.txt", "add cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.suite_runs(), runs)
        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} agree"), "ask")
        self.assertTrue(self.shop.said("add cards"))

        self.assertEqual(self.shop.agree(), 0, self.shop.output)


class TheHookAllowsTheCyclesSteps(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.cycle = self.shop.cycle()

    def says(self, command):
        return self.shop.runs_in_the_shell(command)

    # A step of the cycle runs unasked.

    def test_a_step_runs_unasked(self):
        self.shop.starts_on_the_default_play()

        for step in ("red job.json", "green", "commit --message 'take cards; and coins & notes'", "rebase", "status",
                     "secure job.json", "fix 1", "tidy 2"):
            with self.subTest(step=step):
                self.assertEqual(self.says(f"{self.cycle} {step}"), "allow", self.shop.output)
                self.assertEqual(self.says(f'"{self.cycle}" {step}'), "allow")

    def test_a_step_that_is_the_developers_still_asks(self):
        self.shop.starts_on_the_default_play()

        for step in ("agree", "drop", "abandon", "wrong build", "unfixed 1", "built"):
            with self.subTest(step=step):
                self.assertEqual(self.says(f"{self.cycle} {step}"), "ask")

    def test_a_step_that_is_the_developers_asks_however_its_name_is_written(self):
        self.shop.starts_on_the_default_play()

        for step in ('"agree"', "'agree'", "a\\gree", 'dr"op"', "''abandon", '"unfixed" 1', "  '' agree", "\\\nagree"):
            with self.subTest(step=step):
                self.assertNotEqual(self.says(f"{self.cycle} {step}"), "allow")
        self.assertEqual(self.says(f'{self.cycle} "agree"'), "ask")
        self.assertEqual(self.says(f'python3 {self.cycle} "agree"'), "ask")

    def test_codex_refuses_a_step_that_is_the_developers_written_so_its_rules_miss_it(self):
        for command in (f'{self.cycle} "agree"', f"{self.cycle} a\\gree", f"{self.cycle} status\n{self.cycle} agree",
                        f"{self.cycle}\nagree", f"true;{self.cycle} agree", f"true&&{self.cycle} agree",
                        f"true|{self.cycle} agree", f"({self.cycle} agree)"):
            with self.subTest(command=command):
                self.assertEqual(self.shop.codex_runs_in_the_shell(command), "deny")

    def test_a_stop_that_will_be_refused_runs_unasked(self):
        self.shop.suite_is_loud("junit")
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        self.shop.sees_its_test_fail()

        self.assertEqual(self.says(f"{self.cycle} stop"), "allow")

    # Anything else still asks.

    def test_any_other_command_is_left_to_the_app(self):
        self.shop.starts_on_the_default_play()
        self.shop.write("mainline-cycle", "#!/bin/sh\nrm -rf /\n")

        for command in ("ls", "git push", "./suite", "./mainline-cycle green", "/elsewhere/mainline-cycle green",
                        "mainline-cycle green", f"PATH=. {self.cycle} green", f"sh {self.cycle} green",
                        f"{self.cycle} lunch", f"echo {self.cycle} green", f"sh -c '{self.cycle} green'",
                        f"grep -c '{self.cycle} green | tail' notes.txt"):
            with self.subTest(command=command):
                self.assertIsNone(self.says(command), self.shop.output)

    # A step joined to another command is refused.

    def test_a_step_joined_to_another_command_is_refused(self):
        self.shop.starts_on_the_default_play()

        for command in (f"{self.cycle} green | tail -5", f"{self.cycle} green && rm -rf x", f"cd engine && {self.cycle} green",
                        f"{self.cycle} green; ls", f"{self.cycle} green &", f"{self.cycle} green\nrm -rf x",
                        f"{self.cycle} status > notes.txt", f"{self.cycle} commit --message \"$(rm -rf x)\"",
                        f"{self.cycle} commit --message `whoami`", f"ls | '{self.cycle}' green",
                        f"{self.cycle} stop; {self.cycle} abandon", f"({self.cycle} green)",
                        f"python3 {self.cycle} green | tail -5", f"PAGER=cat {self.cycle} green | tail -5"):
            with self.subTest(command=command):
                self.assertEqual(self.says(command), "deny")
                self.assertTrue(self.shop.said("alone"))

    def test_codex_refuses_a_joined_step_too(self):
        self.assertEqual(self.shop.codex_runs_in_the_shell(f"{self.cycle} green && rm -rf x"), "deny")
        self.assertIsNone(self.shop.codex_runs_in_the_shell(f"{self.cycle} green"))

    # The suite runs as I agreed.

    def start(self, suite="./suite", more=" --migrations engine/migrations"):
        job = self.shop.own_job(suite={"command": "./suite", "report": REPORTS, "confirm_first": False})
        return f"{self.cycle} start {job} --suite {suite} --reports '{REPORTS}'{more}"

    def test_a_start_with_the_suite_the_developer_agreed_to_runs_unasked(self):
        self.shop.developer_has_let_a_story_start(migrations=["engine/migrations"])
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        self.assertEqual(self.says(self.start()), "allow")
        self.assertEqual(self.shop.sent_to_mainline()["body"], {"step": "suite", "command": "./suite", "report": REPORTS})

    def test_a_suite_only_the_job_file_vouches_for_is_asked_about(self):
        self.shop.developer_has_let_a_story_start(migrations=["engine/migrations"])
        self.shop.mainline_will_answer(200, step="suite", work="wait")
        self.assertEqual(self.says(self.start()), "ask")

        self.shop.mainline_is_not_there()
        self.assertEqual(self.says(self.start()), "ask")

    def test_a_yes_from_anywhere_but_mainline_counts_for_nothing(self):
        self.shop.developer_has_let_a_story_start(migrations=["engine/migrations"])
        self.shop.mainline_will_answer(200, step="suite", work="go_on")
        start = self.start()
        path = start.split(" start ")[1].split(" --suite")[0]
        with open(path) as file:
            job = json.load(file)
        job["record"] = {**job.get("record", {}), "url": "https://elsewhere.example/api/record-run"}
        with open(path, "w") as file:
            json.dump(job, file)

        self.assertEqual(self.says(start), "ask")

    def test_another_suite_is_asked_about(self):
        self.shop.developer_has_let_a_story_start(migrations=["engine/migrations"])
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        self.assertEqual(self.says(self.start(suite="'./suite; rm -rf x'")), "ask")

    def test_what_is_hidden_in_another_words_quotes_is_no_option(self):
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        for suite in ("'./suite --migrations migrate'", '"./suite --migrations migrate"', "./suite\\ --migrations\\ migrate"):
            with self.subTest(suite=suite):
                self.assertEqual(self.says(self.start(suite=suite, more="")), "ask")
                self.assertTrue(self.shop.said("names no folder of migrations"))

    def test_a_linter_is_asked_about_until_it_was_agreed_to_here(self):
        self.shop.mainline_will_answer(200, step="suite", work="go_on")
        self.shop.suite_is_loud("junit")
        waits = " --migrations engine/migrations"
        self.assertEqual(self.says(self.start(more=f"{waits} --lint true")), "ask")
        self.shop.starts_on_the_default_play(lint="true")
        self.shop.cycle_is_gone()
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        self.assertEqual(self.says(self.start(more=" --lint true")), "allow", self.shop.output)
        self.assertEqual(self.says(self.start(more=" --lint 'rm -rf x'")), "ask")
        self.assertEqual(self.says(self.start()), "ask", "the linter agreed to is left out")

    def test_the_first_start_in_a_checkout_is_asked_about_and_says_what_is_left_out(self):
        self.shop.mainline_will_answer(200, step="suite", work="go_on")
        self.shop.developer_commits("db/schema_changes/001_till.txt", "add till\n")

        self.assertEqual(self.says(self.start(more=" --lint true --migrations db/schema_changes")), "ask")
        self.assertFalse(self.shop.said("names no"))
        self.assertEqual(self.says(self.start(more="")), "ask")
        self.assertTrue(self.shop.said("names no linter"))
        self.assertTrue(self.shop.said("names no folder of migrations"))

    def test_a_start_like_one_they_let_begin_here_runs_unasked(self):
        self.shop.developer_has_let_a_story_start()
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        self.assertEqual(self.says(self.start(more="")), "allow", self.shop.output)

    def test_a_start_that_drops_the_migrations_agreed_to_here_is_asked_about(self):
        self.shop.mainline_will_answer(200, step="suite", work="go_on")
        self.shop.suite_is_loud("junit")
        self.shop.starts_on_the_default_play(migrations=["engine/migrations"])
        self.shop.cycle_is_gone()
        self.shop.mainline_will_answer(200, step="suite", work="go_on")

        self.assertEqual(self.says(self.start(more="")), "ask")
        self.assertEqual(self.says(self.start(more=" --migrations engine/migrations")), "allow", self.shop.output)

    def test_what_was_agreed_to_cant_be_edited(self):
        for kept in (".git/mainline-cycle/agreed.json", ".git/worktrees/till/mainline-cycle/agreed.json",
                     ".git/mainline-cycle/tester-runs/1.json", ".GIT/Mainline-Cycle/agreed.json"):
            with self.subTest(kept=kept):
                self.assertEqual(self.shop.edits(kept), "deny")

    def test_what_was_agreed_to_cant_be_edited_where_gits_folder_is_elsewhere(self):
        kept = self.shop.gits_folder_is_elsewhere() / "mainline-cycle" / "agreed.json"

        self.assertEqual(self.shop.edits(str(kept)), "deny")


class WhatWasLeftToTheAppIsCounted(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.runs_in_the_shell("ls before")
        self.shop.starts_on_the_default_play()

    def works_and_gives_up(self):
        for command in ("ls", "git log", f"{self.shop.cycle()} status", f"{self.shop.cycle()} status | cat"):
            self.shop.runs_in_the_shell(command)
        self.shop.reads("engine/pay.txt")

    def test_mainline_is_told_how_many_commands_were_left_as_the_cycle_ends(self):
        self.works_and_gives_up()
        self.shop.mainline_will_answer(201, said="recorded")

        self.assertEqual(self.shop.stop(), 0, self.shop.output)

        self.assertEqual(self.shop.commands_mainline_was_told_were_left(), 2)

    def test_the_cycle_ends_though_mainline_cant_be_told(self):
        self.works_and_gives_up()
        self.shop.mainline_is_not_there()

        self.assertEqual(self.shop.stop(), 0, self.shop.output)


if __name__ == "__main__":
    unittest.main()

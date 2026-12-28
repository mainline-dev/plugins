"""Mainline story E69F117C, scenario "The main agent can't write the code":
while a story is being worked, the plugin blocks the main agent's edits and
says which specialist to use. The same hook has Claude Code ask the developer
before a step that is theirs to decide."""

import unittest

from drivers.shop import Shop


class TheMainAgentCantWriteTheCode(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_an_edit_to_the_code_is_blocked_and_the_coding_agent_is_named(self):
        self.shop.start()

        self.assertEqual(self.shop.edits("engine/pay.txt"), "deny")
        self.assertTrue(self.shop.said("coding agent"))
        self.assertFalse(self.shop.said("tester"))

    def test_an_edit_to_the_tests_is_blocked_and_the_tester_is_named(self):
        self.shop.start()

        self.assertEqual(self.shop.edits("checks/cash.sh"), "deny")
        self.assertTrue(self.shop.said("tester"))
        self.assertFalse(self.shop.said("coding agent"))

    def test_what_the_tester_may_not_see_is_the_coding_agents(self):
        self.shop.start()

        self.assertEqual(self.shop.edits("checks/wiring/till.sh"), "deny")
        self.assertTrue(self.shop.said("coding agent"))

    def test_a_folder_named_like_the_tests_is_not_the_testers(self):
        self.shop.start()

        self.assertEqual(self.shop.edits("checks_old/cash.sh"), "deny")
        self.assertTrue(self.shop.said("coding agent"))

    def test_every_tool_that_writes_is_blocked(self):
        self.shop.start()
        file = str(self.shop.checkout / "engine" / "new" / "card.txt")

        self.assertEqual(self.shop.main_agent_tries("Write", file_path=file, content="x"), "deny")
        self.assertEqual(self.shop.main_agent_tries("NotebookEdit", notebook_path=file, new_source="x"), "deny")

    def test_what_the_cycle_remembers_cant_be_edited(self):
        self.shop.start()

        self.assertEqual(self.shop.edits(".git/mainline-cycle/story.json"), "deny")

    def test_a_file_outside_the_checkout_can_be_written(self):
        self.shop.start()

        self.assertIsNone(self.shop.edits("../job.json"))

    def test_a_file_git_ignores_can_be_written(self):
        self.shop.write(".gitignore", "tmp/\n")
        self.shop.git("add", "-A")
        self.shop.git("commit", "-q", "-m", "ignore")
        self.shop.start()

        self.assertIsNone(self.shop.edits("tmp/job.json"))

    def test_nothing_is_blocked_when_no_story_is_being_worked(self):
        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.assertIsNone(self.shop.runs_in_the_shell("ls"))

        self.shop.start()
        self.shop.stop()

        self.assertIsNone(self.shop.edits("engine/pay.txt"))

    def test_a_step_that_is_the_developers_is_asked_about(self):
        self.shop.start()

        for step in ("drop", "stop"):
            self.assertEqual(self.shop.runs_in_the_shell(f"mainline-cycle {step}"), "ask", step)
        self.assertEqual(self.shop.runs_in_the_shell("cd x && /some/where/mainline-cycle  stop"), "ask")

    def test_the_other_steps_are_left_to_claude_code(self):
        self.shop.start()

        for command in ("mainline-cycle red job.json", "mainline-cycle green",
                        "mainline-cycle commit --message 'drop old cards'", "git status"):
            self.assertIsNone(self.shop.runs_in_the_shell(command), command)

    def test_a_start_with_the_suite_mainline_names_runs_without_asking(self):
        job = self.shop.job_naming_the_suite("./suite", "reports/*.xml")

        self.assertIsNone(self.shop.runs_in_the_shell(
            f"mainline-cycle start {job} --suite ./suite --reports 'reports/*.xml' --lint 'make lint' 2>&1 | tail -2"))

    def test_a_start_with_another_suite_is_asked_about(self):
        job = self.shop.job_naming_the_suite("./suite", "reports/*.xml")

        for start in (f"mainline-cycle start {job} --suite 'rm -rf .' --reports 'reports/*.xml'",
                      f"mainline-cycle start {job} --suite ./suite --reports 'elsewhere/*.xml'",
                      f"mainline-cycle start {job} --suite ./suite",
                      f"mainline-cycle start {self.shop._scenario_job('tester', 'Pay by card', 'ABC12345')} "
                      "--suite ./suite --reports 'reports/*.xml'"):
            with self.subTest(start=start):
                self.assertEqual(self.shop.runs_in_the_shell(start), "ask")

    def test_stopping_once_every_commit_is_pushed_runs_without_asking(self):
        self.shop.suite_is_loud("junit")
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.pushes()

        self.assertIsNone(self.shop.runs_in_the_shell("mainline-cycle stop"))

    def test_stopping_before_the_work_is_pushed_is_asked_about(self):
        self.shop.suite_is_loud("junit")
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")

        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle stop"), "ask")

    def test_stopping_part_way_through_a_scenario_is_asked_about(self):
        self.shop.suite_is_loud("junit")
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.pushes()
        self.shop.scenario_is_red("coins", "Pay by coins")

        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle stop"), "ask")

    def test_stopping_before_anything_is_committed_is_asked_about(self):
        self.shop.has_a_remote()
        self.shop.start()

        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle stop"), "ask")

    def test_the_developer_sees_the_commands_before_a_story_starts(self):
        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle start job.json --suite 'make test'"), "ask")
        self.assertTrue(self.shop.said("make test"))

    def test_the_developer_sees_the_migration_they_are_agreeing_to(self):
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, migrations=["migrate"])
        self.shop.scenario_is_red("cards")
        self.shop.write("migrate/001.sql", "create table cards")
        self.shop.built()

        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle agree", inside="engine"), "ask")
        self.assertTrue(self.shop.said("migrate/001.sql"))
        self.assertTrue(self.shop.said("create table cards"))



class TheAppAsksBeforeAYesIsPassedOn(unittest.TestCase):
    """The yes Mainline keeps is the developer's own, given to the app, and
    not only the agent's word for it."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def test_the_developer_sees_the_suite_command_they_are_saying_yes_to(self):
        said = self.shop.main_agent_tries("mcp__plugin_mainline_mainline__agree_suite_command", session="s-1",
                                          story_id="1", command="bin/test --all")

        self.assertEqual(said, "ask")
        self.assertTrue(self.shop.said("bin/test --all"))
        self.assertEqual(self.shop.sent_on, {"story_id": "1", "command": "bin/test --all", "agent_session": "s-1"})

    def test_the_developer_sees_the_answer_they_are_giving_about_a_passing_test(self):
        for answer, words in (("keep", "Keep the test"), ("needs_more_work", "needs more work")):
            with self.subTest(answer=answer):
                said = self.shop.main_agent_tries("mcp__mainline__settle_passing_test", session="s-1", story_id="1",
                                                  scenario="Pay by card", answer=answer)

                self.assertEqual(said, "ask")
                self.assertTrue(self.shop.said(words))
                self.assertTrue(self.shop.said("Pay by card"))

    def test_the_app_asks_even_when_it_names_no_session(self):
        self.assertEqual(self.shop.main_agent_tries("mcp__mainline__agree_suite_command", session=None, command="x"), "ask")

    def test_codex_is_left_to_ask_by_itself(self):
        for tool in ("agree_suite_command", "settle_passing_test"):
            self.assertIsNone(self.shop.codex_tries(f"mcp__mainline__{tool}", story_id="1"), tool)
            self.assertIsNone(self.shop.sent_on)


class AStartWaitsWhenMainlineSaysTo(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)

    def start_with(self, **more):
        return f"mainline-cycle start {self.shop.job_naming_the_suite('./suite', 'reports/*.xml', **more)} " \
               "--suite ./suite --reports 'reports/*.xml'"

    def test_a_suite_the_developer_is_to_say_yes_to_is_asked_about(self):
        self.assertEqual(self.shop.runs_in_the_shell(self.start_with(confirm_first=True)), "ask")
        self.assertTrue(self.shop.said("./suite"))

    def test_a_suite_they_said_yes_to_already_is_not(self):
        self.assertIsNone(self.shop.runs_in_the_shell(self.start_with(confirm_first=False)))

    def test_mainline_is_told_of_the_yes_so_it_is_asked_once(self):
        self.shop.mainline_will_answer(201, said="recorded")

        self.assertEqual(self.shop.runs_the_command(self.start_with(confirm_first=True)), 0, self.shop.output)
        sent = self.shop.sent_to_mainline()
        self.assertEqual(sent["url"], "https://mainline.dev/api/suite-agreements")
        self.assertEqual(sent["body"], {"command": "./suite"})

    def test_mainline_is_told_nothing_when_nobody_was_asked_or_another_suite_runs(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.shop.runs_the_command(self.start_with(confirm_first=False))
        self.assertFalse(self.shop.sent_to_mainline()["sent"])

        self.shop.stop()
        self.shop.runs_the_command(self.start_with(confirm_first=True).replace("--suite ./suite", "--suite 'sh suite'"))
        self.assertFalse(self.shop.sent_to_mainline()["sent"])

    def test_the_story_starts_though_mainline_cant_be_told(self):
        self.assertEqual(self.shop.runs_the_command(self.start_with(confirm_first=True)), 0, self.shop.output)
        self.assertTrue(self.shop.said("asked again"))


if __name__ == "__main__":
    unittest.main()

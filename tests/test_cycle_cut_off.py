"""Mainline story F4C39E8D, "A cycle that was cut off carries on where it
stopped": a step that was killed part way is finished when it is run again,
and nothing it had already done is done twice."""

import unittest

from drivers.shop import Shop

# Two older tests and something they share, in one file, each test a block.
OLDER = """takes() { grep -q "$1" engine/pay.txt; }
cash() {
  takes cash
}
till() {
  takes t
}
cash && till
"""
UPDATED = OLDER.replace("  takes cash\n", "  takes cards\n")


class ACycleThatWasCutOff(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        assert self.shop.sees_its_test_fail() == 0, self.shop.output
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output

    # A step cut off part way is finished.

    def test_a_commit_cut_off_once_git_took_it_is_finished_when_run_again(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(len(self.shop.commits()), 1)
        self.shop.writes_a_test_for("invoices")
        self.assertEqual(self.shop.sees_its_test_fail("Pay by invoice"), 0, self.shop.output)

    def test_until_the_step_is_run_again_no_other_step_is_taken(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()

        self.assertNotEqual(self.shop.built(), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"commit", "abandon"})
        self.assertEqual(self.shop.where(), 0, self.shop.output)
        self.assertEqual(self.shop.steps_it_can_take(), {"commit", "abandon"})

    def test_a_commit_changed_while_the_step_was_cut_off_is_not_taken_for_the_cycles(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()
        self.shop.write("engine/pay.txt", "takes anything\n")
        self.shop.git("commit", "-q", "-a", "--amend", "--no-edit", "--no-verify")
        made = self.shop.commits_made()

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits_made(), made)
        self.assertEqual(self.shop.steps_it_can_take(), {"commit", "abandon"})

    def test_the_developer_can_give_up_a_story_whose_step_was_cut_off(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()

        self.assertEqual(self.shop.gives_up(), 0, self.shop.output)
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.assertEqual(self.shop.steps_it_can_take(), set())
        self.assertEqual(self.shop.where(), 0, self.shop.output)
        self.assertNotIn("commit", self.shop.steps_it_can_take())


class ACommitOfATestersRunsThatWasCutOff(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output

    def test_each_commit_is_made_once_when_the_cycle_was_cut_off_between_them(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        tests, code = self.shop.commits_made()
        self.assertEqual(self.shop.files_in(tests), ["checks/cards.sh"])
        self.assertEqual(self.shop.files_in(code), ["engine/pay.txt"])
        self.assertEqual(self.shop.changed(), [])

    def test_a_commit_somebody_else_made_meanwhile_is_not_taken_for_the_cycles(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()
        self.shop.developer_commits("engine/notes.txt", "a note\n")
        made = self.shop.commits_made()

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits_made(), made)

    def test_a_commit_of_a_run_changed_meanwhile_is_not_taken_for_the_cycles(self):
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()
        self.shop.write("checks/cards.sh", "exit 0\n")
        self.shop.git("commit", "-q", "--amend", "--no-edit", "--no-verify", "checks/cards.sh")
        made = self.shop.commits_made()

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits_made(), made)

    def test_what_changed_in_the_checkout_meanwhile_is_not_committed_and_stops_the_next_step(self):
        built = self.shop.holds("engine/pay.txt")
        self.shop.next_commit_cuts_the_cycle_off()
        self.shop.commit()
        self.shop.write("engine/pay.txt", "takes anything\n")

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(self.shop.holds_at("HEAD", "engine/pay.txt"), built)
        self.shop.tester_will_test_for("invoices")
        self.assertNotEqual(self.shop.red("Pay by invoice"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)


class ARebaseThatWasCutOff(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")

    def test_it_is_made_again_from_the_commits_as_they_were(self):
        self.shop.next_rebase_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.assertEqual("refunds cash\n", self.shop.holds("engine/refunds.txt"))
        self.assertEqual(self.shop.review(), 0, self.shop.output)
        self.shop.tester_will_test_for("coins")
        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)

    def test_what_was_written_in_the_checkout_meanwhile_is_set_aside_and_not_lost(self):
        self.shop.next_rebase_cuts_the_cycle_off()
        self.shop.rebase()
        self.shop.write("engine/pay.txt", "half an idea\n")
        self.shop.write("engine/notes.txt", "a note\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.assertEqual(self.shop.set_aside("engine/pay.txt"), ["half an idea\n"])
        self.assertEqual(self.shop.set_aside("engine/notes.txt"), ["a note\n"])
        self.assertEqual(self.shop.changed(), [])

    def test_nothing_is_set_aside_when_nothing_was_written_meanwhile(self):
        self.shop.next_rebase_cuts_the_cycle_off()
        self.shop.rebase()

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.assertEqual(self.shop.set_aside("engine/pay.txt"), [])


class ASpecialistsRunThatWasNeverRecorded(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=200))

    # A specialist's run that was never recorded.

    def test_a_testers_run_is_recorded_once_when_the_cycle_stopped_just_after_it(self):
        self.shop.tester_will_test_for("cards")
        self.shop.next_lint_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.red(), 0)

        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 1)
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        tests, code = self.shop.commits_made()
        self.assertEqual(self.shop.files_in(tests), ["checks/cards.sh"])
        self.assertEqual(self.shop.files_in(code), ["engine/pay.txt"])

    def test_until_the_step_is_run_again_the_run_is_kept_and_no_other_step_is_taken(self):
        self.shop.tester_will_test_for("cards")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.red()

        self.assertNotEqual(self.shop.drop(), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"red", "abandon"})
        self.assertEqual(self.shop.changed(), ["checks/cards.sh"])

    def test_the_testers_test_is_held_to_what_its_run_left(self):
        self.shop.tester_will_test_for("cards")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.red()
        written = self.shop.holds("checks/cards.sh")
        self.shop.write("checks/cards.sh", "exit 1\n")

        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(self.shop.holds("checks/cards.sh"), written)
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(self.shop.holds_at(self.shop.commits_made()[0], "checks/cards.sh"), written)

    def test_what_was_written_after_a_testers_run_is_set_aside_and_not_lost(self):
        self.shop.tester_will_test_for("cards")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.red()
        self.shop.write("checks/cards.sh", "exit 1\n")
        self.shop.write("engine/notes.txt", "a note\n")

        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(self.shop.set_aside("checks/cards.sh"), ["exit 1\n"])
        self.assertEqual(self.shop.set_aside("engine/notes.txt"), ["a note\n"])
        self.assertIsNone(self.shop.holds("engine/notes.txt"))

    def test_a_testers_run_is_taken_up_only_for_the_scenario_it_was_run_on(self):
        self.shop.tester_will_test_for("cards")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.red()

        self.assertNotEqual(self.shop.red("Pay by invoice"), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"red", "abandon"})
        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_a_refactoring_is_taken_up_only_as_the_suggestion_it_was_made_for(self):
        self.shop.scenario_is_committed("cards")
        self.shop.refactorer_will_suggest("Extract Function", "Rename Variable")
        assert self.shop.suggest() == 0, self.shop.output
        self.shop.refactorer_will("printf 'takes cash, takes cards\\n' > engine/pay.txt")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.tidy(1)

        self.assertNotEqual(self.shop.tidy(2), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"tidy", "abandon"})
        self.assertEqual(self.shop.tidy(1), 0, self.shop.output)
        self.assertEqual(self.shop.commit("extract function"), 0, self.shop.output)
        self.assertEqual(self.shop.tidies(2), 0, self.shop.output)

    def test_a_commit_made_while_a_testers_run_was_cut_off_is_not_taken_into_the_story(self):
        self.shop.tester_will_test_for("cards")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.red()
        self.shop.write("engine/notes.txt", "a note\n")
        self.shop.git("add", "engine/notes.txt")
        self.shop.git("commit", "-q", "-m", "a note", "engine/notes.txt")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"red", "abandon"})

    def test_a_commit_made_while_a_refactoring_was_cut_off_is_not_taken_into_the_story(self):
        self.shop.scenario_is_committed("cards")
        self.shop.refactorer_will_suggest("Extract Function")
        assert self.shop.suggest() == 0, self.shop.output
        self.shop.refactorer_will("printf 'takes cash, takes cards\\n' > engine/pay.txt")
        self.shop.next_lint_cuts_the_cycle_off()
        self.shop.tidy(1)
        self.shop.developer_commits("engine/notes.txt", "a note\n")

        self.assertNotEqual(self.shop.tidy(1), 0)
        self.assertEqual(self.shop.steps_it_can_take(), {"tidy", "abandon"})

    def test_a_refactoring_the_refactorer_made_is_made_once(self):
        self.shop.scenario_is_committed("cards")
        self.shop.refactorer_will_suggest("Extract Function")
        assert self.shop.suggest() == 0, self.shop.output
        self.shop.refactorer_will("printf 'takes cash, takes cards\\n' > engine/pay.txt")
        self.shop.next_lint_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.tidy(1), 0)

        self.assertEqual(self.shop.tidy(1), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("refactorer")), 2)
        self.assertEqual(self.shop.commit("extract function"), 0, self.shop.output)
        self.assertEqual(self.shop.changed(), [])


class AnUpdateOfAnOlderTestThatWasNeverRecorded(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.write("checks/cash.sh", OLDER)
        self.shop.git("commit", "-q", "-a", "-m", "older tests")
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=200))
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.shop.mainline_will_answer(201, said="recorded", work="update")
        assert self.shop.says_wrong("test") == 0, self.shop.output

    def test_the_older_test_is_updated_once(self):
        self.shop.tester_will_write("checks/cash.sh", UPDATED)
        self.shop.next_lint_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.update(), 0)

        self.assertEqual(self.shop.update(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 2)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual([["checks/cards.sh"], ["checks/cash.sh"], ["engine/pay.txt"]],
                         [self.shop.files_in(commit) for commit in self.shop.commits_made()])


class AFinishedStepRunAgain(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.starts_on_the_default_play()
        self.shop.writes_a_test_for("cards")
        assert self.shop.sees_its_test_fail() == 0, self.shop.output
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output

    # A finished step run again changes nothing.

    def test_a_commit_run_again_changes_nothing_and_is_told_it_is_done(self):
        assert self.shop.commit() == 0, self.shop.output
        made, ran = self.shop.commits_made(), self.shop.suite_runs()

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(self.shop.commits_made(), made)
        self.assertEqual(self.shop.suite_runs(), ran)
        self.assertIn("red", self.shop.steps_it_can_take())

    def test_asking_where_the_cycle_is_in_between_makes_no_difference(self):
        assert self.shop.commit() == 0, self.shop.output
        made = self.shop.commits_made()
        self.shop.where()

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(self.shop.commits_made(), made)

    def test_a_build_already_checked_is_not_checked_again(self):
        ran = self.shop.suite_runs()

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.suite_runs(), ran)
        self.assertIn("commit", self.shop.steps_it_can_take())

    def test_a_build_changed_since_it_was_checked_is_checked_again(self):
        ran = self.shop.suite_runs()
        self.shop.agent_adds("coins")

        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.suite_runs(), ran + 1)

    def test_a_step_that_was_refused_is_not_done(self):
        self.shop.refuse_commits("no commits today")
        assert self.shop.commit() != 0
        self.shop.allow_commits()

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(len(self.shop.commits_made()), 1)

    def test_what_the_cycle_remembers_of_the_story_is_the_developers_alone_to_read(self):
        self.assertEqual(self.shop.others_can_read_what_the_cycle_remembers(), [])
        assert self.shop.commit() == 0, self.shop.output

        self.assertEqual(self.shop.others_can_read_what_the_cycle_remembers(), [])


class ASpecialistsStepRunAgain(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def test_the_same_job_gets_no_second_run(self):
        self.assertEqual(self.shop.red_with_the_same_job(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 1)
        self.assertEqual(self.shop.changed(), ["checks/cards.sh"])

    def test_a_new_job_for_the_scenario_has_another_test_written(self):
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 2)


class TwoSessionsInOneCheckout(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        assert self.shop.starts_on_the_default_play() == 0, self.shop.output
        self.shop.writes_a_test_for("cards")

    # A second session is turned away.

    def test_a_second_session_is_turned_away_whichever_step_it_takes(self):
        self.shop.from_another_session()

        self.assertNotEqual(self.shop.starts_on_the_default_play(), 0)
        self.assertNotEqual(self.shop.sees_its_test_fail(), 0)
        self.assertEqual(self.shop.steps_it_can_take(), set())
        self.shop.from_the_first_session()
        self.assertEqual(self.shop.sees_its_test_fail(), 0, self.shop.output)

    def test_the_second_session_can_ask_where_the_cycle_is(self):
        self.shop.from_another_session()

        self.assertEqual(self.shop.where(), 0, self.shop.output)
        self.assertEqual(self.shop.step_it_is_on(), "ready")


class ACheckoutASessionHolds(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.from_another_session()
        assert self.shop.starts_on_the_default_play() == 0, self.shop.output

    def test_the_developer_can_give_the_story_up_from_either_session(self):
        self.shop.from_the_first_session()

        self.assertEqual(self.shop.gives_up(), 0, self.shop.output)
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)

    def test_a_session_whose_app_is_gone_holds_the_checkout_no_longer(self):
        self.shop.its_session_dies()
        self.shop.writes_a_test_for("cards")

        self.assertEqual(self.shop.sees_its_test_fail(), 0, self.shop.output)

    def test_the_session_that_took_the_checkout_over_holds_it_from_then_on(self):
        self.shop.its_session_dies()
        self.shop.writes_a_test_for("cards")
        self.shop.sees_its_test_fail()
        self.shop.from_another_session()

        self.assertNotEqual(self.shop.sees_its_test_fail(), 0)


class TheSessionWorkingAStoryDied(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.from_another_session()
        assert self.shop.starts_on_the_default_play() == 0, self.shop.output
        self.shop.writes_a_test_for("cards")
        assert self.shop.sees_its_test_fail() == 0, self.shop.output
        self.shop.its_session_dies()

    # A session that died frees the checkout.

    def test_a_new_session_takes_up_the_story_and_carries_on_from_the_last_finished_step(self):
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.assertEqual(self.shop.step_it_is_on(), "red")
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_the_session_that_began_a_story_is_told_where_it_is_when_it_starts_it_again(self):
        self.shop.starts_on_the_default_play()

        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.assertEqual(self.shop.step_it_is_on(), "red")
        self.assertEqual(self.shop.changed(), ["checks/cards.sh"])

    def test_another_story_is_not_begun_over_the_one_left_there(self):
        self.assertNotEqual(self.shop.tries_the_default_play_with(self.shop.own_job(story="DEF67890")), 0)
        self.shop.where()
        self.assertEqual(self.shop.step_it_is_on(), "red")


if __name__ == "__main__":
    unittest.main()

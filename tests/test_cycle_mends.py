"""Mainline story CBF77EC8, "My agent's cycle mends the faults it knows, and
asks me one thing about the rest": a fault with one safe way on is mended
without anybody being asked, and the cycle carries on."""

import unittest

from drivers.shop import Shop


class TheSameCommitsAfterARebase(unittest.TestCase):
    """Trunk moved on, and the story's commits were put onto it with git
    itself, so each has a new hash and holds the same change."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()

    # The same commits after a rebase.

    def test_the_next_step_is_taken_from_the_commits_as_they_are_now(self):
        self.shop.tester_will_test_for("coins")

        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)
        self.assertEqual("refunds cash\n", self.shop.holds("engine/refunds.txt"))

    def test_the_story_is_known_by_its_commits_as_they_are_now(self):
        self.assertEqual(self.shop.review(), 0, self.shop.output)

    def test_the_suite_runs_on_them_before_the_cycle_carries_on(self):
        ran = self.shop.suite_runs()

        self.shop.review()

        self.assertEqual(self.shop.suite_runs(), ran + 1)

    def test_the_cycle_ends_on_them_once_they_are_pushed(self):
        self.shop.pushes()
        self.shop.mainline_will_answer(200, trunk="green")

        self.assertEqual(self.shop.stop(), 0, self.shop.output)
        self.assertEqual(self.shop.sent_to_mainline()["body"], {"commit": self.shop.head()})

    def test_a_commit_by_hand_on_top_of_them_still_stops_the_cycle(self):
        self.shop.commits_by_hand("note it", {"engine/notes.txt": "by hand\n"})
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_a_commit_whose_change_is_another_now_still_stops_the_cycle(self):
        self.shop.write("engine/pay.txt", "takes cash\ntakes  cards\n")
        self.shop.git("commit", "-q", "-a", "--amend", "--no-edit", "--no-verify")
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)

    def test_a_commit_that_says_something_else_now_still_stops_the_cycle(self):
        self.shop.git("commit", "-q", "--amend", "-m", "[ABC12345] take cards, and more", "--no-verify")
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)

    def test_something_changed_in_the_checkout_as_well_still_stops_the_cycle(self):
        self.shop.write("engine/pay.txt", "takes anything\n")

        self.assertNotEqual(self.shop.review(), 0)
        self.assertEqual(self.shop.runs("reviewer"), [])


class CommitsPutOntoATrunkTheyFailOn(unittest.TestCase):
    """What trunk gained breaks the story's commits, which git put onto it
    without a conflict."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("checks/refunds.sh", "grep -q refunds engine/pay.txt\n")
        self.shop.rebases_by_hand()

    def test_the_cycle_stops_and_leaves_the_commits_as_they_are(self):
        head = self.shop.head()
        self.shop.tester_will_test_for("coins")

        self.assertNotEqual(self.shop.red("Pay by coins"), 0)
        self.assertEqual(head, self.shop.head())
        self.assertEqual(len(self.shop.runs("tester")), 1)


class TrunkPulledInWithGitItself(unittest.TestCase):
    """Trunk moved on, and was pulled into the checkout with git itself
    where none of the story's commits needed to move."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)

    def test_the_cycle_carries_on_before_the_storys_first_commit(self):
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(), 0, self.shop.output)

    def test_the_cycle_carries_on_once_the_storys_commits_are_on_trunk(self):
        self.shop.scenario_is_committed("cards")
        self.shop.pushes()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()

        self.assertEqual(self.shop.review(), 0, self.shop.output)

    def test_a_commit_trunk_doesnt_have_still_stops_the_cycle(self):
        self.shop.commits_by_hand("note it", {"engine/notes.txt": "by hand\n"})
        self.shop.tester_will_test_for("cards")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(self.shop.runs("tester"), [])

    def test_a_checkout_put_back_to_an_older_commit_still_stops_the_cycle(self):
        self.shop.scenario_is_committed("cards")
        self.shop.git("reset", "-q", "--hard", "HEAD^")

        self.assertNotEqual(self.shop.review(), 0)
        self.assertEqual(self.shop.runs("reviewer"), [])


class ARebaseWithGitItselfWhileAScenarioIsInHand(unittest.TestCase):
    """The story's commits moved while a test was waiting to be built for."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.scenario_is_red("coins", "Pay by coins")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.git("pull", "-q", "--rebase", "--autostash")

    def test_the_cycle_stops_at_the_next_step(self):
        self.shop.agent_adds("coins")

        self.assertNotEqual(self.shop.built(), 0)


class AFileTheStoryNeverTouched(unittest.TestCase):
    """Something that is no step of the story writes a file into the checkout
    between two steps, as an editor, a tool or the computer itself does."""

    LEFT = "left by something else\n"

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output
        self.shop.write("notes/seen.txt", self.LEFT)

    # A file the story never touched.

    def test_the_step_runs_and_the_file_is_left_as_it_is(self):
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

        self.assertEqual(self.LEFT, self.shop.holds("notes/seen.txt"))
        self.assertEqual(self.shop.not_tracked(), ["notes/seen.txt"])
        self.assertEqual(len(self.shop.commits()), 2)

    def test_no_later_step_takes_it_either(self):
        self.shop.commit()

        self.shop.scenario_is_committed("coins")

        self.assertEqual(self.LEFT, self.shop.holds("notes/seen.txt"))
        self.assertEqual(self.shop.not_tracked(), ["notes/seen.txt"])

    def test_it_is_still_left_alone_when_what_it_holds_changes(self):
        self.shop.commit()
        self.shop.write("notes/seen.txt", "and more\n")

        self.shop.scenario_is_committed("coins")

        self.assertEqual(self.shop.not_tracked(), ["notes/seen.txt"])

    def test_it_stops_nothing_once_it_has_gone_again(self):
        self.shop.commit()
        self.shop.takes_away("notes/seen.txt")

        self.shop.scenario_is_committed("coins")

        self.assertEqual(self.shop.changed(), [])

    def test_work_thrown_away_leaves_the_file_where_it_is(self):
        self.assertEqual(self.shop.drop(), 0, self.shop.output)

        self.assertEqual(self.LEFT, self.shop.holds("notes/seen.txt"))
        self.assertEqual(self.shop.changed(), ["notes/seen.txt"])

    def test_a_file_the_main_agent_wrote_with_its_own_tools_still_stops_the_cycle(self):
        self.shop.edits("notes/seen.txt")

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits(), [])

    def test_a_file_that_was_there_and_changed_still_stops_the_cycle(self):
        self.shop.write("checks/cash.sh", "true\n")

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits(), [])

    def test_a_file_somebody_staged_still_stops_the_cycle(self):
        self.shop.git("add", "notes/seen.txt")

        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.commits(), [])

    def test_a_file_left_alone_is_the_storys_once_the_main_agent_writes_it(self):
        self.shop.commit()
        self.shop.scenario_is_red("coins", "Pay by coins")
        self.shop.edits("notes/seen.txt")
        self.shop.agent_adds("coins")
        assert self.shop.built() == 0, self.shop.output

        self.assertEqual(self.shop.commit("take coins"), 0, self.shop.output)
        self.assertEqual(self.shop.not_tracked(), [])
        self.assertIn("notes/seen.txt", self.shop.files_in("HEAD"))


class ASpecialistsDroppedReply(unittest.TestCase):
    """A specialist's provider cuts its reply short, so the run ends early
    with nothing handed in."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)

    # A specialist's dropped reply is tried again.

    def test_the_specialist_is_run_again_and_the_step_carries_on(self):
        self.shop.reply_is_cut_short("tester", after="echo half > checks/half.sh")
        self.shop.tester_will_test_for("cards")

        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 2)
        self.assertEqual(self.shop.changed(), ["checks/cards.sh"])

    def test_the_run_tried_again_is_given_the_same_job(self):
        self.shop.reply_is_cut_short("tester")
        self.shop.tester_will_test_for("cards")

        self.shop.red()

        first, again = self.shop.runs("tester")
        self.assertEqual(first["job"], again["job"])

    def test_a_reviewer_whose_reply_was_dropped_is_run_again_too(self):
        self.shop.scenario_is_committed("cards")
        self.shop.reply_is_cut_short("reviewer")

        self.assertEqual(self.shop.review(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("reviewer")), 2)

    def test_a_run_refused_for_what_it_changed_is_not_run_again(self):
        self.shop.tester_will_break_its_job()

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)


class TheHistorySaysWhatWasMended(unittest.TestCase):
    """The cycle tells Mainline of each fault it mended, with the story's
    pass, and Mainline keeps it in the story's history."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output

    def a_file_appears(self):
        self.shop.write("notes/seen.txt", "left by something else\n")

    # The history says what was mended.

    def test_mainline_is_told_what_went_wrong_and_what_the_cycle_did_about_it(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.a_file_appears()

        self.assertEqual(self.shop.commit(), 0, self.shop.output)

        told = self.shop.mends_mainline_was_told()
        self.assertEqual([each["fault"] for each in told], ["file_appeared"])
        self.assertTrue(told[0]["what"].strip() and told[0]["did"].strip(), told)

    def test_it_is_told_with_the_storys_pass_which_is_on_no_command_line(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.a_file_appears()

        self.shop.commit()

        self.assertEqual(self.shop.mends_were_sent_with(), {"pass": "pass-for-one-run.signed", "on_command_line": False,
                                                            "to": "https://mainline.dev/api/mended"})

    def test_commits_taken_up_on_a_newer_trunk_are_told(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.shop.commit()
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()

        self.assertEqual(self.shop.review(), 0, self.shop.output)

        self.assertEqual([each["fault"] for each in self.shop.mends_mainline_was_told()], ["commits_moved"])

    def test_a_dropped_reply_tried_again_is_told(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.shop.commit()
        self.shop.reply_is_cut_short("reviewer")

        self.assertEqual(self.shop.review(), 0, self.shop.output)

        self.assertEqual([each["fault"] for each in self.shop.mends_mainline_was_told()], ["reply_cut_short"])

    def test_a_mend_is_told_once(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.a_file_appears()
        self.shop.commit()

        self.shop.scenario_is_committed("coins")

        self.assertEqual(len(self.shop.mends_mainline_was_told()), 1)

    def test_the_step_carries_on_when_mainline_is_not_there_and_tells_it_after_a_later_step(self):
        self.a_file_appears()
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(self.shop.mends_mainline_was_told(), [])

        self.shop.mainline_will_answer(201, said="recorded")
        self.shop.where()

        self.assertEqual([each["fault"] for each in self.shop.mends_mainline_was_told()], ["file_appeared"])

    def test_a_mainline_that_refuses_it_is_not_told_again(self):
        self.shop.mainline_will_answer(404)
        self.a_file_appears()
        self.shop.commit()

        self.shop.where()
        self.shop.where()

        self.assertEqual(len(self.shop.mends_mainline_was_told()), 1)


class TheLimitIsReached(unittest.TestCase):
    """The team sets in Mainline how many times the cycle may try to mend a
    fault, and each job says how many."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")

    def reply_is_cut_short(self, times):
        for _ in range(times):
            self.shop.reply_is_cut_short("tester")
        self.shop.tester_will_test_for("cards")

    # The limit is reached.

    def test_the_cycle_stops_trying_and_the_developer_is_asked_what_to_do(self):
        self.shop.team_lets_the_cycle_try(1)
        self.shop.start(reports=True)
        self.reply_is_cut_short(times=2)

        self.assertNotEqual(self.shop.red(), 0)

        self.assertEqual(len(self.shop.runs("tester")), 2)
        self.assertEqual(self.shop.changed(), [])
        (asked,) = self.shop.asked()
        self.assertTrue(asked["question"])
        self.assertIn(len(asked["answers"]), (2, 3, 4))

    def test_it_tries_as_many_times_as_the_team_set(self):
        self.shop.team_lets_the_cycle_try(3)
        self.shop.start(reports=True)
        self.reply_is_cut_short(times=3)

        self.assertEqual(self.shop.red(), 0, self.shop.output)
        self.assertEqual(len(self.shop.runs("tester")), 4)

    def test_a_team_that_set_nothing_has_it_try_twice(self):
        self.shop.start(reports=True)
        self.reply_is_cut_short(times=3)

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(len(self.shop.runs("tester")), 3)

    def test_the_tries_begin_again_with_each_run(self):
        self.shop.team_lets_the_cycle_try(1)
        self.shop.start(reports=True)
        self.reply_is_cut_short(times=1)
        assert self.shop.red() == 0, self.shop.output
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0 and self.shop.commit() == 0, self.shop.output
        self.shop.reply_is_cut_short("tester")
        self.shop.tester_will_test_for("coins")

        self.assertEqual(self.shop.red("Pay by coins"), 0, self.shop.output)

    def test_the_limit_is_the_one_the_newest_job_gives(self):
        self.shop.team_lets_the_cycle_try(1)
        self.shop.start(reports=True)
        self.shop.team_lets_the_cycle_try(2)
        self.reply_is_cut_short(times=2)

        self.assertEqual(self.shop.red(), 0, self.shop.output)

    def test_a_limit_that_is_no_number_of_times_is_not_taken(self):
        for said in (-1, "many", True, 2.5):
            with self.subTest(said):
                shop = Shop()
                self.addCleanup(shop.close)
                shop.suite_is_loud("junit")
                shop.team_lets_the_cycle_try(said)
                shop.start(reports=True)
                for _ in range(3):
                    shop.reply_is_cut_short("tester")

                self.assertNotEqual(shop.red(), 0)
                self.assertEqual(len(shop.runs("tester")), 3)


class ATeamThatLetsTheCycleMendNothing(unittest.TestCase):
    """The team set the number of tries to none, so every fault is theirs to
    decide."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.follows_a_trunk()
        self.shop.team_lets_the_cycle_try(0)
        self.shop.start(reports=True)

    def test_a_dropped_reply_is_not_tried_again(self):
        self.shop.reply_is_cut_short("tester")

        self.assertNotEqual(self.shop.red(), 0)
        self.assertEqual(len(self.shop.runs("tester")), 1)
        self.assertEqual(len(self.shop.asked()), 1)

    def test_a_file_that_appears_stops_the_cycle(self):
        self.shop.scenario_is_red("cards")
        self.shop.agent_adds("cards")
        assert self.shop.built() == 0, self.shop.output
        self.shop.write("notes/seen.txt", "left by something else\n")

        self.assertNotEqual(self.shop.commit(), 0)

    def test_commits_put_onto_a_newer_trunk_stop_the_cycle(self):
        self.shop.scenario_is_committed("cards")
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")
        self.shop.rebases_by_hand()

        self.assertNotEqual(self.shop.review(), 0)

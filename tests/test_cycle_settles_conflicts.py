"""Mainline story 022C5CEC: trunk changed what a finished story changes too.
The cycle settles what it safely can, and asks the developer once about the
rest."""

import time
import unittest

from drivers.shop import Shop

HELPER = "checks/wiring/till.txt"


class AFinishedStory(unittest.TestCase):
    """A story on the default play, whose one scenario is committed: it
    changed the app's code and a helper of the tests."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.developer_commits(HELPER, "opens with a key\n")
        self.shop.follows_a_trunk()
        self.assertEqual(self.shop.starts_on_the_default_play(), 0, self.shop.output)
        self.shop.writes_a_test_for("cards")
        self.shop.write(HELPER, "opens with a card\n")
        self.assertEqual(self.shop.sees_its_test_fail(), 0, self.shop.output)
        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take cards"), 0, self.shop.output)
        self.was = self.shop.head()
        self.ran = len(self.shop.order())

    def another_scenario_is_committed(self, word):
        """Once its test is written."""
        self.assertEqual(self.shop.sees_its_test_fail(f"Pay by {word}"), 0, self.shop.output)
        self.shop.agent_adds(word)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(f"take {word}"), 0, self.shop.output)


class AConflictInATestHelperSettlesItself(AFinishedStory):
    def test_a_conflict_in_a_test_helper_settles_itself(self):
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds(HELPER), "opens with a code\n")
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cards\n")
        self.assertEqual(self.shop.order()[self.ran:], ["suite"])
        self.assertEqual(self.shop.asked(), [])
        self.assertEqual(self.shop.changed(), [])

    def test_lines_of_the_helper_only_the_story_changed_are_kept_too(self):
        lines = [f"till {number}\n" for number in range(9)]
        self.shop.writes_a_test_for("coins")
        self.shop.write("checks/wiring/tills.txt", "".join(lines))
        self.another_scenario_is_committed("coins")
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)
        self.shop.writes_a_test_for("notes")
        self.shop.write("checks/wiring/tills.txt", "".join(["the story's first\n", *lines[1:8], "the story's last\n"]))
        self.another_scenario_is_committed("notes")
        self.shop.trunk_moves("checks/wiring/tills.txt", "".join(["trunk's first\n", *lines[1:]]))

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds("checks/wiring/tills.txt"),
                         "".join(["trunk's first\n", *lines[1:8], "the story's last\n"]))

    def test_a_helper_trunk_took_away_stays_away(self):
        self.shop.trunk_takes_away(HELPER)

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertIsNone(self.shop.holds(HELPER))
        self.assertEqual(self.shop.changed(), [])

    def test_a_commit_trunks_version_leaves_empty_is_no_longer_the_storys(self):
        self.shop.refactorer_will_suggest("Name the till")
        self.assertEqual(self.shop.suggest(), 0, self.shop.output)
        self.assertEqual(self.shop.tidies(1), 0, self.shop.output)
        self.shop.write(HELPER, "opens with a named card\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("name the till"), 0, self.shop.output)
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        left = self.shop.commits_not_on_trunk()
        self.assertEqual(list(left.values()), ["[ABC12345] take cards", "[ABC12345] take coins"])
        self.assertEqual(self.shop.review(commits=list(left)), 0, self.shop.output)

    def test_a_commit_that_conflicted_stays_the_storys_whatever_its_message_says(self):
        self.shop.writes_a_test_for("coins")
        self.shop.write(HELPER, "opens with a coin\n")
        self.assertEqual(self.shop.sees_its_test_fail("Pay by coins"), 0, self.shop.output)
        self.shop.agent_adds("coins")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.commit("take coins\n\n# of every size\n\nThe last line."), 0, self.shop.output)
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        last = list(self.shop.commits_not_on_trunk())[-1:]
        self.assertNotEqual(self.shop.review(commits=list(self.shop.commits_not_on_trunk())[:1]), 0)
        self.assertIn(last[0][:12], self.shop.output)

    def test_a_team_that_has_the_cycle_mend_nothing_is_asked(self):
        self.shop.team_lets_the_cycle_try(0)
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")
        was = self.shop.head()
        self.shop.trunk_moves(HELPER, "opens with a code\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(len(self.shop.asked()), 1)
        self.assertEqual(self.shop.head(), was)


class AConflictInAppCodeIsMineToDecide(AFinishedStory):
    def test_a_conflict_in_app_code_is_mine_to_decide(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        self.assertIn("takes cash only", asked["question"])
        self.assertIn("takes cards", asked["question"])
        self.assertEqual(self.shop.versions_shown(), {"engine/pay.txt": {
            "trunk": ["takes cash only"], "story": ["takes cash", "takes cards"]}})
        self.assertTrue(self.shop.has_the_agent_recommend_one(), self.shop.output)
        self.assertEqual(self.shop.head(), self.was)
        self.assertEqual(self.shop.changed(), [])

    def test_conflicts_in_several_commits_are_one_question(self):
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")
        self.shop.writes_a_test_for("notes")
        self.shop.write("engine/till.txt", "one drawer\n")
        self.another_scenario_is_committed("notes")
        was = self.shop.head()
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\n")
        self.shop.trunk_moves("engine/till.txt", "two drawers\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(len(self.shop.asked()), 1)
        self.assertEqual(self.shop.versions_shown(), {
            "engine/pay.txt": {"trunk": ["takes cash only"],
                               "story": ["takes cash", "takes cards", "takes coins", "takes notes"]},
            "engine/till.txt": {"trunk": ["two drawers"], "story": ["one drawer"]}})
        self.assertEqual(self.shop.head(), was)

    def test_a_file_trunk_took_away_is_shown_as_gone(self):
        self.shop.trunk_takes_away("engine/pay.txt")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(self.shop.versions_shown(), {"engine/pay.txt": {
            "trunk": ["(no such file)"], "story": ["takes cash", "takes cards"]}})

    def test_the_question_never_shows_what_reads_like_a_key(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash with key a1b2c3d4e5f6a7b8c9d0e1f2\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        self.assertIn("takes cash with key", asked["question"])
        self.assertNotIn("a1b2c3d4e5f6a7b8c9d0e1f2", asked["question"])

    def test_the_question_never_shows_what_reads_like_a_secret(self):
        for line, secret, rest in (
                ('password = "hunter2"', "hunter2", "password = ..."),
                ("DB_PASSWORD: correct-horse", "correct-horse", "DB_PASSWORD: ..."),
                ('{"api_key": "a few words", "till": 1}', "few words", '"api_key": ...'),
                ("Authorization: Bearer abc.def", "abc.def", "Authorization: ..."),
                ("secret 'open sesame' now", "sesame", "secret ..."),
                ('tills = {"token": "a", "tokens": ["b", "open sesame"]}', "sesame", '"token": ...'),
                ('credentials["till"] = "open sesame"', "sesame", "credentials[..."),
                ("postgres://till:pa55@db/shop", "pa55", "postgres://...@db/shop"),
                ("signs with wJalrXUtnFEMI/K7MDENG+bPxRfiCY", "K7MDENG", "signs with ..."),
                ("-----BEGIN PRIVATE KEY----- MIIEow", "MIIEow", "PRIVATE KEY----- ..."),
                ("the till in the big hall by the door signs with the key wJalrXUtnFEMIK7MDENGbPxRfiCYEXAMPLEKEY", "wJalr",
                 "signs with the key ...")):
            with self.subTest(line):
                self.shop.trunk_moves("engine/pay.txt", f"{line}\n")

                self.assertNotEqual(self.shop.rebase(), 0)

                (asked,) = self.shop.asked()
                self.assertIn(rest, asked["question"])
                self.assertNotIn(secret, asked["question"])
                self.assertEqual(self.shop.versions_shown()["engine/pay.txt"]["trunk"], [line])

    def test_a_secret_on_the_line_below_its_name_is_left_out_too(self):
        self.shop.trunk_moves("engine/keys.txt", "password:\n  opening\n")
        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.shop.writes_a_test_for("coins")
        self.shop.write("engine/keys.txt", "password:\n  swordfish\n")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves("engine/keys.txt", "password:\n  hunter2\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        self.assertIn("engine/keys.txt. Trunk has: .... The story has: ....", asked["question"])

    def test_a_secret_in_a_files_name_is_never_told_to_mainline(self):
        self.shop.writes_a_test_for("coins")
        self.shop.write("engine/password=hunter2", "one\n")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves("engine/password=hunter2", "two\n")

        self.assertNotEqual(self.shop.rebase(), 0)
        (asked,) = self.shop.asked()
        self.assertEqual(self.shop.picks("Keep trunk's version"), 0, self.shop.output)

        self.assertIn("engine/password=...", asked["question"])
        self.assertNotIn("hunter2", asked["question"] + str(self.shop.mends_mainline_was_told()))

    def test_a_secret_under_a_name_in_brackets_is_left_out_too(self):
        for number, given in enumerate(('till["password"] = "hunter two"', "till['api_key']='hunter two'", 'till[:secret] = "hunter two"',
                                        'if password != "hunter two"')):
            with self.subTest(given):
                self.shop.trunk_moves("engine/pay.txt", f"{given}\nin till {number}\n")

                self.assertNotEqual(self.shop.rebase(), 0)

                (asked,) = self.shop.asked()
                self.assertNotIn("hunter", asked["question"])
                self.assertIn(f"in till {number}", asked["question"])

    def test_a_key_in_a_files_name_is_never_told_to_mainline_in_part_either(self):
        for name in ("Ab1+Cd2+Ef3+Gh4+Ij5+Kl6=.txt", "Ab1Cd2Ef3Gh4Ij5Kl6Mn7/" + "drawer/" * 6 + "till.txt"):
            with self.subTest(name):
                self.shop.trunk_moves(f"engine/{name}", "one drawer\n")
                self.assertEqual(self.shop.rebase(), 0, self.shop.output)
                self.shop.writes_a_test_for(f"coins{len(name)}")
                self.shop.write(f"engine/{name}", "two drawers\n")
                self.another_scenario_is_committed(f"coins{len(name)}")
                self.shop.trunk_moves(f"engine/{name}", "no drawer\n")

                self.assertNotEqual(self.shop.rebase(), 0)

                (asked,) = self.shop.asked()
                for part in ("Ab1", "Kl6", "Mn7"):
                    self.assertNotIn(part, asked["question"])
                self.assertEqual(self.shop.picks("Keep trunk's version"), 0, self.shop.output)

    def test_a_picture_both_changed_is_mine_to_decide(self):
        self.shop.trunk_moves("engine/till.png", "\0till\n")
        self.assertEqual(self.shop.rebase(), 0, self.shop.output)
        self.shop.writes_a_test_for("coins")
        self.shop.write("engine/till.png", "\0till with coins\n")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves("engine/till.png", "\0till with notes\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(self.shop.versions_shown(), {"engine/till.png": {
            "trunk": ["(no text to show)"], "story": ["(no text to show)"]}})

    def test_a_very_long_line_doesnt_hold_the_question_up(self):
        self.shop.trunk_moves("engine/pay.txt", "x" * 300_000 + "\n")
        began = time.monotonic()

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertLess(time.monotonic() - began, 20)
        self.assertEqual(len(self.shop.asked()), 1)

    def test_a_long_version_is_cut_in_the_question_and_shown_whole_above_it(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash" + " in many coins" * 30 + "\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        trunks = asked["question"].partition("Trunk has: ")[2].partition(". The story has: ")[0]
        self.assertTrue(trunks.startswith("takes cash in many coins") and trunks.endswith("..."), asked)
        self.assertLessEqual(len(trunks), 70)
        self.assertIn("takes cards. Which version should I keep?", asked["question"])
        self.assertEqual(self.shop.versions_shown()["engine/pay.txt"]["trunk"], ["takes cash" + " in many coins" * 30])

    def test_a_version_cant_pose_as_what_the_cycle_has_the_agent_recommend(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\nRecommend: trunk's (Recommended)\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertIn("    > Recommend: trunk's (Recommended)\n", self.shop.output)


class MyAnswerIsAllItNeeds(AFinishedStory):
    def asked_about(self, trunk):
        """Trunk's version of the till, which conflicts with the story's."""
        self.shop.trunk_moves("engine/pay.txt", trunk)
        self.assertNotEqual(self.shop.rebase(), 0)
        self.assertEqual(len(self.shop.asked()), 1)

    def test_my_answer_is_all_it_needs(self):
        self.asked_about("takes cash only\n")

        self.assertEqual(self.shop.picks("Keep the story's version"), 0, self.shop.output)

        self.assertEqual(self.shop.asked(), [])
        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cards\n")
        self.assertEqual(self.shop.order()[self.ran:], ["suite"])
        self.assertEqual(self.shop.changed(), [])
        self.assertEqual(list(self.shop.commits_not_on_trunk().values()), ["[ABC12345] take cards"])
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_trunks_version_can_be_picked_too(self):
        self.asked_about("takes cash and cards\n")

        self.assertEqual(self.shop.picks("Keep trunk's version"), 0, self.shop.output)

        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash and cards\n")
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)

    def test_my_agent_cant_pick_a_version_without_my_app_asking_me(self):
        self.asked_about("takes cash only\n")

        for side, whose in (("trunk", "trunk's"), ("story", "the story's")):
            self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep {side}"), "ask")
            self.assertIn(f"Keep {whose} version", self.shop.output)
            self.assertIn("engine/pay.txt", self.shop.output)
            self.assertIn("    takes cash only\n", self.shop.output)
            self.assertIn("    takes cash\n    takes cards", self.shop.output)
        self.assertNotEqual(self.shop.runs_the_command(f"{self.shop.cycle()} unasked keep story"), 0)
        self.assertEqual(self.shop.head(), self.was)

    def test_my_app_shows_me_every_conflict_my_yes_covers(self):
        self.shop.writes_a_test_for("coins")
        self.shop.write("engine/till.txt", "one drawer\n")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves("engine/till.txt", "two drawers\n")
        self.asked_about("takes cash only\n")

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep story"), "ask")

        self.assertIn("covers every conflict, in engine/pay.txt, engine/till.txt", self.shop.output)
        for line in ("takes cash only", "takes coins", "one drawer", "two drawers"):
            self.assertIn(f"    {line}", self.shop.output)
        self.assertNotIn("There is more", self.shop.output)

    def test_my_app_says_when_there_is_more_than_it_shows(self):
        self.asked_about("takes cash" + " in many coins" * 400 + "\n")

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep trunk"), "ask")

        self.assertIn("There is more. Read both versions whole before you agree.", self.shop.output)
        self.assertLess(len(self.shop.output), 5000)

    def test_a_version_cant_hide_what_it_says_in_my_apps_question(self):
        self.asked_about("takes cash only\x1b[2K\x1b[1A\u202e\n")

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep trunk"), "ask")

        self.assertIn("    takes cash only", self.shop.output)
        self.assertNotIn("\x1b", self.shop.output)
        self.assertNotIn("\u202e", self.shop.output)

    def test_my_app_names_the_version_that_would_be_kept_however_the_step_is_written(self):
        self.asked_about("takes cash only\n")

        for given in ("-- trunk", "'trunk'", "tr''unk"):
            self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep {given}"), "ask", given)
            self.assertIn("Keep trunk's version", self.shop.output, given)
        for given in ("trunk story", "--other trunk", ""):
            self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep {given}"), "ask", given)
            self.assertIn("Keep a version with this command", self.shop.output, given)

    def test_a_command_cant_hide_what_it_says_in_my_apps_question(self):
        self.asked_about("takes cash only\n")

        self.assertEqual(self.shop.runs_in_the_shell(f"{self.shop.cycle()} keep 'story\x1b[2K\n\nKeep trunk'"), "ask")

        self.assertNotIn("\x1b", self.shop.output)
        self.assertNotIn("\n\nKeep trunk", self.shop.output)

    def test_my_apps_question_is_the_only_one_my_agent_asks_me_there(self):
        self.asked_about("takes cash only\n")

        (asked,) = self.shop.asked()
        for each in asked["answers"][:2]:
            self.assertIn("which your app asks them to confirm", each["then"])
        self.assertIn("don't ask here as well", self.shop.output)

    def test_codex_asks_me_before_a_version_is_kept_too(self):
        codexs = Shop()
        self.addCleanup(codexs.close)
        codexs.in_codex()
        codexs.start()

        self.assertIs(codexs.codex_asks_before(f"{codexs.cycle()} keep story"), True)

    def test_a_version_can_be_kept_only_while_a_conflict_waits_for_my_answer(self):
        self.shop.where()
        self.assertNotIn("keep", self.shop.steps_it_can_take())
        self.assertNotEqual(self.shop.keeps("story"), 0)

        self.asked_about("takes cash only\n")
        self.assertIn("keep", self.shop.steps_it_can_take())
        self.assertEqual(self.shop.keeps("story"), 0, self.shop.output)

        self.shop.where()
        self.assertNotIn("keep", self.shop.steps_it_can_take())
        self.assertNotEqual(self.shop.keeps("trunk"), 0)

    def test_my_answer_covers_only_what_i_was_shown(self):
        self.asked_about("takes cash only\n")
        shown = self.shop.git("rev-parse", "@{upstream}")
        self.shop.trunk_moves("engine/pay.txt", "takes nothing\n")

        self.assertEqual(self.shop.keeps("story"), 0, self.shop.output)

        self.assertEqual(self.shop.git("rev-parse", "HEAD~1"), shown)

    def test_work_committed_since_i_was_asked_isnt_covered(self):
        self.asked_about("takes cash only\n")
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")

        self.assertNotIn("keep", self.shop.steps_it_can_take())
        self.assertNotEqual(self.shop.keeps("story"), 0)

    def test_an_answer_cut_off_part_way_finishes_when_it_is_run_again(self):
        self.asked_about("takes cash only\n")
        self.shop.next_rebase_cuts_the_cycle_off()
        self.assertNotEqual(self.shop.keeps("story"), 0)

        self.assertEqual(self.shop.keeps("story"), 0, self.shop.output)

        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cards\n")
        self.assertEqual(self.shop.changed(), [])


class ASuiteThatFailsAfterAConflictStopsThePush(AFinishedStory):
    def test_a_suite_that_fails_after_a_conflict_stops_the_push(self):
        self.shop.trunk_moves(HELPER, "opens with a code\n")
        self.shop.trunk_moves("checks/refunds.sh", "grep -q refunds engine/pay.txt\n")
        trunk = self.shop.trunk_is_at()

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        self.assertIn("refunds", asked["question"])
        self.assertIn(f"trunk's version of {HELPER}", asked["question"])
        self.assertEqual(self.shop.trunk_is_at(), trunk)
        self.assertEqual(self.shop.head(), self.was)
        self.assertEqual(self.shop.holds(HELPER), "opens with a card\n")
        self.assertEqual(self.shop.changed(), [])

    def test_i_am_told_what_failed_after_my_own_pick_too(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\n")
        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertNotEqual(self.shop.picks("Keep trunk's version"), 0)

        (asked,) = self.shop.asked()
        self.assertIn("cards", asked["question"])
        self.assertEqual(self.shop.head(), self.was)
        self.assertEqual(self.shop.keeps("story"), 0, self.shop.output)


class TheStoryIsNeverShownAsGivenUp(AFinishedStory):
    """What Mainline is told is what the story's history says."""

    SETTLING = "rebase conflict is being settled"

    def setUp(self):
        super().setUp()
        self.shop.mainline_will_answer(201, said="recorded")

    def test_the_story_is_never_shown_as_given_up(self):
        self.shop.trunk_moves(HELPER, "opens with a code\n")
        self.shop.trunks_suite_needs_mainline_told(self.SETTLING)

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        (told,) = self.shop.mends_mainline_was_told()
        self.assertIn(self.SETTLING, told["what"])
        self.assertIn(HELPER, told["what"])
        self.assertIn("trunk's version", told["did"])
        self.assertIsNone(self.shop.told_mainline_it_was_given_up())

    def test_the_question_i_am_asked_says_so_too(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        self.assertIn(self.SETTLING, asked["question"])
        self.assertIsNone(self.shop.told_mainline_it_was_given_up())

    def test_my_pick_is_told_as_the_conflict_being_settled(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash only\n")
        self.assertNotEqual(self.shop.rebase(), 0)
        self.assertEqual(self.shop.mends_mainline_was_told(), [])

        self.assertEqual(self.shop.picks("Keep the story's version"), 0, self.shop.output)

        (told,) = self.shop.mends_mainline_was_told()
        self.assertIn(self.SETTLING, told["what"])
        self.assertIn("the story's version", told["did"])
        self.assertIsNone(self.shop.told_mainline_it_was_given_up())

    def test_a_rebase_with_no_conflict_says_nothing_of_one(self):
        self.shop.trunk_moves("engine/refunds.txt", "refunds cash\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.mends_mainline_was_told(), [])


class LinesAddedSideBySideAreBothKept(AFinishedStory):
    def test_lines_added_side_by_side_are_both_kept(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash\ntakes cheques\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cheques\ntakes cards\n")
        self.assertEqual(self.shop.order()[self.ran:], ["suite"])
        self.assertEqual(self.shop.asked(), [])
        self.assertEqual(self.shop.changed(), [])

    def test_lines_each_of_my_commits_added_are_all_kept(self):
        self.shop.writes_a_test_for("coins")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves("engine/pay.txt", "takes cash\ntakes cheques\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds("engine/pay.txt"), "takes cash\ntakes cheques\ntakes cards\ntakes coins\n")
        self.assertEqual(len(self.shop.commits_not_on_trunk()), 2)

    def test_lines_added_side_by_side_in_a_test_helper_are_both_kept(self):
        self.shop.writes_a_test_for("coins")
        self.shop.write(HELPER, "opens with a card\nshuts by itself\n")
        self.another_scenario_is_committed("coins")
        self.assertTrue(self.shop.pushes_to_trunk(), self.shop.output)
        self.shop.writes_a_test_for("notes")
        self.shop.write(HELPER, "opens with a card\nshuts by itself\nrings once\n")
        self.another_scenario_is_committed("notes")
        self.shop.trunk_moves(HELPER, "opens with a card\nshuts by itself\nlights up\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        self.assertEqual(self.shop.holds(HELPER), "opens with a card\nshuts by itself\nlights up\nrings once\n")

    def test_a_file_both_of_us_made_is_mine_to_decide(self):
        self.shop.writes_a_test_for("coins")
        self.shop.write("engine/till.txt", "one drawer\n")
        self.another_scenario_is_committed("coins")
        self.shop.trunk_moves("engine/till.txt", "two drawers\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        self.assertEqual(self.shop.versions_shown(), {
            "engine/till.txt": {"trunk": ["two drawers"], "story": ["one drawer"]}})

    def test_mainline_is_told_both_were_kept(self):
        self.shop.mainline_will_answer(201, said="recorded")
        self.shop.trunk_moves("engine/pay.txt", "takes cash\ntakes cheques\n")

        self.assertEqual(self.shop.rebase(), 0, self.shop.output)

        (told,) = self.shop.mends_mainline_was_told()
        self.assertIn("kept both", told["did"])
        self.assertNotIn("trunk's version", told["did"])

    def test_a_suite_that_fails_on_both_together_stops_it_too(self):
        self.shop.trunk_moves("engine/pay.txt", "takes cash\ntakes cheques\n")
        self.shop.trunk_moves("checks/last.sh", "tail -n 1 engine/pay.txt | grep -q cheques\n")

        self.assertNotEqual(self.shop.rebase(), 0)

        (asked,) = self.shop.asked()
        self.assertIn("last", asked["question"])
        self.assertIn("both sides' lines in engine/pay.txt", asked["question"])
        self.assertEqual(self.shop.head(), self.was)


if __name__ == "__main__":
    unittest.main()

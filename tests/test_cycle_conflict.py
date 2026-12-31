"""New work can break an older acceptance test. Then one of the two is wrong,
or the build is, and only the developer can say which. The cycle stops,
shows the older test beside the scenario, and asks."""

import unittest

from drivers.shop import Shop


class AnOlderTestBreaks(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def test_the_cycle_stops_at_the_conflict_and_shows_the_older_test_beside_the_scenario(self):
        self.shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("Till cash"), self.shop.output)
        self.assertTrue(self.shop.said("Scenario: Pay by card"), self.shop.output)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_a_builder_job_cannot_resolve_a_conflict(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.assertNotEqual(self.shop.built(), 0)
        self.assertNotEqual(self.shop.green(), 0)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)

    def test_until_the_developer_answers_green_asks_again_and_nothing_is_edited(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.shop.write("engine/pay.txt", "takes cash and cards\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)
        self.assertNotEqual(self.shop.edits("engine/pay.txt"), None)

    def test_only_the_scenarios_own_test_failing_is_no_conflict(self):
        self.shop.write("engine/pay.txt", "takes cash\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertFalse(self.shop.said("which is wrong"), self.shop.output)
        self.assertTrue(self.shop.said("The suite still fails"), self.shop.output)



class TheReportNamesNoFileOrTheWrongOne(unittest.TestCase):
    """A report's word for which file a test is in can't be relied on, so the
    older test is found by its own name in the tester's files."""

    def conflict(self, reported_file):
        shop = Shop()
        self.addCleanup(shop.close)
        shop.write("checks/cash.sh", "# cash\ngrep -q cash engine/pay.txt\n")
        shop.git("commit", "-q", "-a", "-m", "named")
        shop.suite_is_loud("junit")
        shop.suite_names_the_file_of_each_test(as_=reported_file)
        shop.start(reports=True)
        shop.scenario_is_red("cards")
        shop.write("engine/pay.txt", "takes cards\n")
        self.assertNotEqual(shop.built(), 0)
        return shop

    def test_the_file_that_holds_the_test_is_shown_when_the_report_names_another(self):
        shop = self.conflict("checks/helpers.sh")

        self.assertTrue(shop.said("Till cash [checks/cash.sh]"), shop.output)

    def test_the_cycle_still_stops_when_the_report_names_no_file(self):
        shop = self.conflict(None)

        self.assertTrue(shop.said("Till cash [checks/cash.sh]"), shop.output)
        self.assertTrue(shop.said("which is wrong"), shop.output)

    def test_a_unit_test_that_fails_is_no_conflict_though_an_acceptance_test_says_its_name(self):
        shop = Shop()
        self.addCleanup(shop.close)
        shop.write("checks/cash.sh", "# cash\ngrep -q cash engine/pay.txt\n")
        shop.write("engine/units.txt", "cash\n")
        shop.git("add", "-A")
        shop.git("commit", "-q", "-m", "a unit test")
        shop.suite_is_loud("junit")
        shop.suite_names_the_file_of_each_test(as_="engine/units.txt")
        shop.start(reports=True)
        shop.scenario_is_red("cards")
        shop.write("engine/pay.txt", "takes cards\n")

        self.assertNotEqual(shop.built(), 0)
        self.assertFalse(shop.said("which is wrong"), shop.output)


class TheBuildIsWrong(unittest.TestCase):
    """The developer says the older test and the scenario are both right, so
    the build has to change."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def test_repeated_conflicts_stay_with_the_agent(self):
        for _ in range(3):
            self.shop.write("engine/pay.txt", "takes cards\n")
            self.assertNotEqual(self.shop.built(), 0)
            self.assertTrue(self.shop.said("Till cash"), self.shop.output)
            self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)
            self.assertNotIn("builder", self.shop.output)

        self.shop.agent_adds("cash")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.runs("builder"), [])
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_the_main_agent_builds_again_when_it_built(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()

        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)
        self.assertIsNone(self.shop.edits("engine/pay.txt"))
        self.shop.write("engine/pay.txt", "takes cash and cards\n")
        self.assertEqual(self.shop.built(), 0, self.shop.output)

    def test_only_the_developer_gives_the_answer(self):
        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle wrong build"), "ask")

    def test_there_is_nothing_to_answer_without_a_conflict(self):
        self.assertNotEqual(self.shop.says_wrong("build"), 0)



class TheScenarioIsWrong(unittest.TestCase):
    """The developer says the older test is right and the scenario isn't.
    The cycle tells Mainline itself, and drops the work only once Mainline
    has taken it."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")

    def conflict(self):
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()

    def test_mainline_is_told_naming_the_test_then_the_work_is_dropped(self):
        self.conflict()
        self.shop.mainline_will_answer(201, said="recorded", work="drop")

        self.assertEqual(self.shop.says_wrong("scenario"), 0, self.shop.output)
        sent = self.shop.sent_to_mainline()
        self.assertEqual("https://mainline.dev/api/wrong-scenarios", sent["url"])
        self.assertEqual({"tests": ["checks/cash.sh: cash"]}, sent["body"])
        self.assertIn("Authorization: Bearer pass-for-one-run.signed", sent["headers"])
        self.assertFalse(sent["pass_on_command_line"])
        self.assertEqual("takes cash\n", self.shop.holds("engine/pay.txt"))
        self.assertIsNone(self.shop.holds("checks/cards.sh"))
        self.assertTrue(self.shop.said("skip"), self.shop.output)

    def test_mainline_having_it_already_still_drops_the_work(self):
        self.conflict()
        self.shop.mainline_will_answer(409, said="used", work="drop")

        self.assertEqual(self.shop.says_wrong("scenario"), 0, self.shop.output)
        self.assertEqual("takes cash\n", self.shop.holds("engine/pay.txt"))

    def test_nothing_is_dropped_when_mainline_refuses_it(self):
        self.conflict()
        self.shop.mainline_will_answer(409, said="not_worked", work="keep")

        self.assertNotEqual(self.shop.says_wrong("scenario"), 0)
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))
        self.assertTrue(self.shop.said("409"), self.shop.output)
        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)

    def test_nothing_is_dropped_when_mainline_cant_be_reached(self):
        self.conflict()
        self.shop.mainline_is_not_there()

        self.assertNotEqual(self.shop.says_wrong("scenario"), 0)
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))

    def test_nothing_is_sent_to_an_address_that_isnt_mainlines(self):
        self.shop.job_records_elsewhere()
        self.shop.scenario_is_red("cards")
        self.conflict()
        self.shop.mainline_will_answer(201, said="recorded", work="drop")

        self.assertNotEqual(self.shop.says_wrong("scenario"), 0)
        self.assertFalse(self.shop.sent_to_mainline()["sent"])
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))

    def test_only_the_developer_gives_the_answer(self):
        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle wrong scenario"), "ask")
        self.assertTrue(self.shop.said("scenario"), self.shop.output)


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


class TheOlderTestIsOutOfDate(unittest.TestCase):
    """The developer says the older test is out of date. Mainline is told,
    and the tester brings that one test in line with the scenario."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.write("checks/cash.sh", OLDER)
        self.shop.git("commit", "-q", "-a", "-m", "older tests")
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.shop.mainline_will_answer(201, said="recorded", work="update")

    def out_of_date(self):
        self.assertEqual(self.shop.says_wrong("test"), 0, self.shop.output)

    def test_mainline_is_told_which_test_is_out_of_date_and_the_work_is_kept(self):
        self.out_of_date()

        sent = self.shop.sent_to_mainline()
        self.assertEqual("https://mainline.dev/api/outdated-tests", sent["url"])
        self.assertEqual({"tests": ["checks/cash.sh: cash"]}, sent["body"])
        self.assertFalse(sent["pass_on_command_line"])
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))
        self.assertTrue(self.shop.said("checks/cash.sh: cash"), self.shop.output)

    def test_nothing_goes_on_when_mainline_doesnt_take_it(self):
        self.shop.mainline_will_answer(409, said="not_worked", work="keep")

        self.assertNotEqual(self.shop.says_wrong("test"), 0)
        self.assertNotEqual(self.shop.update(), 0)
        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)

    def test_the_tester_updates_that_test_and_the_scenario_can_be_committed(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", UPDATED)

        self.assertEqual(self.shop.update(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(UPDATED, self.shop.holds_at("HEAD", "checks/cash.sh"))

    def test_each_of_the_testers_runs_is_a_commit_of_its_own(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", UPDATED)
        self.shop.update()
        self.shop.commit()

        self.assertEqual([["checks/cards.sh"], ["checks/cash.sh"], ["engine/pay.txt"]],
                         [self.shop.files_in(commit) for commit in self.shop.commits_made()])

    def test_a_change_to_another_test_in_the_file_is_taken_back(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", UPDATED.replace("  takes t\n", "  true\n"))

        self.assertNotEqual(self.shop.update(), 0)
        self.assertEqual(OLDER, self.shop.holds("checks/cash.sh"))
        self.assertTrue(self.shop.said("more than that test"), self.shop.output)

    def test_a_change_to_what_the_tests_share_is_taken_back(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", OLDER.replace('grep -q "$1" engine/pay.txt', "true"))

        self.assertNotEqual(self.shop.update(), 0)
        self.assertEqual(OLDER, self.shop.holds("checks/cash.sh"))

    def test_a_line_added_above_only_to_bring_in_what_the_test_needs_is_kept(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", ". /dev/null\n" + UPDATED)

        self.assertEqual(self.shop.update(), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(". /dev/null\n" + UPDATED, self.shop.holds_at("HEAD", "checks/cash.sh"))

    def test_any_other_line_added_above_is_taken_back(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", "true\n" + UPDATED)

        self.assertNotEqual(self.shop.update(), 0)
        self.assertEqual(OLDER, self.shop.holds("checks/cash.sh"))

    def test_a_test_whose_name_begins_anothers_is_told_from_it(self):
        self.shop.drop()
        first = "# cash comes first\ncash_back() {\n  true\n}\n"
        self.shop.stop()
        self.shop.write("checks/cash.sh", first + OLDER)
        self.shop.git("commit", "-q", "-a", "-m", "cash back")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", first + UPDATED)

        self.assertEqual(self.shop.update(), 0, self.shop.output)

    def test_an_older_test_renamed_or_removed_is_taken_back(self):
        for text in (UPDATED.replace("cash() {", "money() {"), OLDER.replace("cash() {\n  takes cash\n}\n", "")):
            self.shop.scenario_is_red("cards")
            self.shop.write("engine/pay.txt", "takes cards\n")
            self.shop.built()
            self.out_of_date()
            self.shop.tester_will_write("checks/cash.sh", text)

            self.assertNotEqual(self.shop.update(), 0)
            self.assertEqual(OLDER, self.shop.holds("checks/cash.sh"))

    def test_the_tester_can_try_again_after_a_run_was_taken_back(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", "true\n")
        self.shop.update()
        self.shop.tester_will_write("checks/cash.sh", UPDATED)

        self.assertEqual(self.shop.update(), 0, self.shop.output)

    def test_an_update_that_still_fails_is_asked_about_again(self):
        self.out_of_date()
        self.shop.tester_will_write("checks/cash.sh", OLDER.replace("takes cash\n", "takes coins\n"))

        self.assertNotEqual(self.shop.update(), 0)
        self.assertTrue(self.shop.said("which is wrong"), self.shop.output)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_only_a_job_for_the_test_said_to_be_out_of_date_is_run(self):
        self.out_of_date()

        for job in ({"name": "till"}, {"file": "checks/cards.sh"}, {"name": None}, {"scenario": "Pay by coin"},
                    {"job_for": "builder"}):
            self.assertNotEqual(self.shop.update(**job), 0, job)
        self.assertEqual(1, len(self.shop.runs("tester")))

    def test_no_run_is_paid_for_when_the_test_cant_be_found_in_its_file(self):
        self.shop.drop()
        self.shop.stop()
        self.shop.suite_is_loud_by_test("checks/cash.sh", ["cash-1"])
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.out_of_date()
        ran = len(self.shop.runs("tester"))

        self.assertNotEqual(self.shop.update("cash-1"), 0)
        self.assertTrue(self.shop.said("can't be found"), self.shop.output)
        self.assertEqual(ran, len(self.shop.runs("tester")))

    def test_no_update_is_run_until_the_developer_says_so(self):
        self.assertNotEqual(self.shop.update(), 0)
        self.assertEqual(1, len(self.shop.runs("tester")))

    def test_the_main_agent_edits_nothing_meanwhile(self):
        self.out_of_date()

        self.assertEqual("deny", self.shop.edits("checks/cash.sh"))
        self.assertEqual("deny", self.shop.edits("engine/pay.txt"))

    def test_only_the_developer_gives_the_answer(self):
        self.assertEqual("ask", self.shop.runs_in_the_shell("mainline-cycle wrong test"))
        self.assertTrue(self.shop.said("out of date"), self.shop.output)


class TwoOlderTestsAreOutOfDate(unittest.TestCase):
    """Both are in one file, so the second update holds the first's work."""

    def test_each_is_updated_by_a_run_of_its_own_and_committed_as_that_run_left_it(self):
        shop = Shop()
        self.addCleanup(shop.close)
        older = "cash() {\n  grep -q cash engine/pay.txt\n}\ncoins() {\n  grep -q coins engine/pay.txt\n}\n"
        shop.write("engine/pay.txt", "takes cash and coins\n")
        shop.write("checks/cash.sh", older + '"$1"\n')
        shop.suite_is_loud_by_test("checks/cash.sh", ["cash", "coins"])
        shop.start(reports=True)
        shop.scenario_is_red("cards")
        shop.write("engine/pay.txt", "takes cards\n")
        shop.built()
        shop.mainline_will_answer(201, said="recorded", work="update")
        self.assertEqual(shop.says_wrong("test"), 0, shop.output)
        self.assertEqual({"tests": ["checks/cash.sh: cash", "checks/cash.sh: coins"]}, shop.sent_to_mainline()["body"])

        first = shop.holds("checks/cash.sh").replace("-q cash", "-q cards")
        second = first.replace("-q coins", "-q cards")
        shop.tester_will_write("checks/cash.sh", first)
        self.assertEqual(shop.update("cash"), 0, shop.output)
        self.assertTrue(shop.said("checks/cash.sh: coins"), shop.output)
        self.assertNotEqual(shop.commit(), 0)
        shop.tester_will_write("checks/cash.sh", second)
        self.assertEqual(shop.update("coins"), 0, shop.output)
        self.assertEqual(shop.commit(), 0, shop.output)

        _, one, two, code = shop.commits_made()
        self.assertEqual([first, second], [shop.holds_at(commit, "checks/cash.sh") for commit in (one, two)])
        self.assertEqual(["engine/pay.txt"], shop.files_in(code))


# Two older tests in one file, each with its name in quotes and a line above
# it that says what it is for.
KEPT = """case "$1" in
  # the till opens
  "till")
    grep -q t engine/pay.txt
    ;;
esac
"""
BOTH = KEPT.replace("  # the till", """  # paying with cash
  "cash")
    grep -q cash engine/pay.txt
    ;;

  # the till""")


class TheOlderTestThatGoesIsNumbered(unittest.TestCase):
    """The runner numbers the tests of a group, as minitest does, so taking
    one out gives the scenario's own test, after it, another number."""

    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.write("checks/cash.sh", BOTH)
        self.shop.suite_is_loud_by_test("checks/cash.sh", ["cash", "till"], numbered=True)
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.shop.mainline_will_answer(201, said="recorded", work="keep", without=["checks/cash.sh: cash"])

    def test_the_scenarios_own_test_is_still_known_and_can_be_committed(self):
        self.assertEqual(self.shop.says_wrong("gone"), 0, self.shop.output)
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_the_scenarios_own_test_is_not_taken_for_an_older_one_when_it_fails(self):
        self.shop.says_wrong("gone")
        self.shop.write("engine/pay.txt", "takes nothing\n")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertFalse(self.shop.said("older acceptance test"), self.shop.output)
        self.assertNotEqual(self.shop.commit(), 0)

    def test_the_scenarios_own_test_must_still_run(self):
        self.shop.says_wrong("gone")
        self.shop.suite_is_changed(leaves_out="cards")

        self.assertNotEqual(self.shop.built(), 0)
        self.assertTrue(self.shop.said("not in the report"), self.shop.output)


class TheOlderTestShouldGo(unittest.TestCase):
    """The behaviour the older test checks was dropped on purpose, and the
    developer says the test should go. The cycle takes out that test alone,
    with no run to pay for, and tells Mainline what it left."""

    def setUp(self):
        self.conflict(BOTH)

    def conflict(self, older):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.older = older
        self.shop.write("checks/cash.sh", older)
        self.shop.suite_is_loud_by_test("checks/cash.sh", ["cash", "till"])
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        self.shop.write("engine/pay.txt", "takes cards\n")
        self.shop.built()
        self.mainline_takes_it()

    def mainline_takes_it(self):
        self.shop.mainline_will_answer(201, said="recorded", work="keep", without=["checks/cash.sh: cash"])

    def test_that_test_alone_is_taken_out_and_the_scenario_can_be_committed(self):
        self.assertEqual(self.shop.says_wrong("gone"), 0, self.shop.output)

        self.assertEqual(KEPT, self.shop.holds("checks/cash.sh"))
        self.assertEqual("takes cards\n", self.shop.holds("engine/pay.txt"))
        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual([["checks/cards.sh"], ["checks/cash.sh"], ["engine/pay.txt"]],
                         [self.shop.files_in(commit) for commit in self.shop.commits_made()][-3:])
        self.assertEqual(1, len(self.shop.runs("tester")))

    def test_mainline_is_told_which_test_went_and_what_that_left(self):
        self.shop.says_wrong("gone")

        sent = self.shop.sent_to_mainline()
        left = self.shop.git("hash-object", "checks/cash.sh").strip()
        self.assertEqual("https://mainline.dev/api/removed-tests", sent["url"])
        self.assertEqual({"tests": ["checks/cash.sh: cash"], "files": {"checks/cash.sh": left}}, sent["body"])
        self.assertFalse(sent["pass_on_command_line"])

    def test_the_commit_says_an_older_test_was_removed(self):
        self.shop.says_wrong("gone")
        self.shop.commit()

        self.assertIn("older test removed for pay by card", self.shop.git("log", "--format=%s"))

    def test_it_is_put_back_when_mainline_doesnt_take_it(self):
        self.shop.mainline_will_answer(409, said="not_worked", work="keep", without=[])

        self.assertNotEqual(self.shop.says_wrong("gone"), 0)
        self.assertEqual(BOTH, self.shop.holds("checks/cash.sh"))
        self.assertNotEqual(self.shop.commit(), 0)
        self.assertEqual(self.shop.says_wrong("build"), 0, self.shop.output)

    def test_a_mainline_that_says_nothing_of_the_test_hasnt_taken_it(self):
        self.shop.mainline_will_answer(201, said="recorded", work="keep")

        self.assertNotEqual(self.shop.says_wrong("gone"), 0)
        self.assertEqual(BOTH, self.shop.holds("checks/cash.sh"))

    def test_the_developer_can_say_so_after_the_tester_changed_nothing(self):
        self.shop.mainline_will_answer(201, said="recorded", work="update")
        self.shop.says_wrong("test")
        self.assertNotEqual(self.shop.update(), 0)
        self.mainline_takes_it()

        self.assertEqual(self.shop.says_wrong("gone"), 0, self.shop.output)
        self.assertEqual(KEPT, self.shop.holds("checks/cash.sh"))
        self.assertEqual(self.shop.commit(), 0, self.shop.output)

    def test_no_other_answer_is_taken_once_the_test_is_out_of_date(self):
        self.shop.mainline_will_answer(201, said="recorded", work="update")
        self.shop.says_wrong("test")

        self.assertNotEqual(self.shop.says_wrong("build"), 0)

    def test_a_name_two_tests_in_the_file_share_is_the_developers_to_sort_out(self):
        twice = BOTH + BOTH
        self.conflict(twice)

        self.assertNotEqual(self.shop.says_wrong("gone"), 0)
        self.assertTrue(self.shop.said("more than once"), self.shop.output)
        self.assertEqual(twice, self.shop.holds("checks/cash.sh"))
        self.assertFalse(self.shop.sent_to_mainline()["sent"])

    def test_nothing_goes_while_no_older_test_is_broken(self):
        self.shop.says_wrong("gone")
        self.shop.commit()

        self.assertNotEqual(self.shop.says_wrong("gone"), 0)
        self.assertEqual(KEPT, self.shop.holds("checks/cash.sh"))

    def test_only_the_developer_gives_the_answer(self):
        self.assertEqual("ask", self.shop.runs_in_the_shell("mainline-cycle wrong gone"))
        self.assertTrue(self.shop.said("should go"), self.shop.output)

    def test_the_question_says_the_test_can_go(self):
        self.shop.built()

        self.assertTrue(self.shop.said("should go"), self.shop.output)


if __name__ == "__main__":
    unittest.main()

"""Mainline story 81CC44CA, "My agent's cycle takes only the steps its play
allows, and tells me where it is": the cycle keeps one table of the steps
that can be taken from each step it can be on. A step taken out of order is
refused, and the refusal names the steps that can be taken instead."""

import unittest

from drivers.shop import Shop


class TheCycleTakesOnlyTheStepsItsTableAllows(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        self.addCleanup(self.shop.close)
        self.shop.suite_is_loud("junit")

    def test_a_step_out_of_order_is_refused(self):
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards")
        made = self.shop.commits_made()

        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.commits_made(), made)
        self.assertIn("green", self.shop.steps_it_can_take())
        self.assertNotIn("commit", self.shop.steps_it_can_take())

    def test_where_the_story_is(self):
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.scenario_is_red("cheques", "Pay by cheque")

        self.assertEqual(self.shop.where(), 0, self.shop.output)

        self.assertEqual(self.shop.step_it_is_on(), "red")
        self.assertEqual(self.shop.still_owed(), ["scenario", "push"])

    def test_the_steps_come_from_the_play(self):
        self.shop.play_has("tester", "builder", "refactorer")
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")

        self.shop.where()

        self.assertIn("tidying", self.shop.still_owed())

    def test_a_play_with_no_tidying_owes_none(self):
        self.shop.play_has("tester", "builder")
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")

        self.shop.where()

        self.assertNotIn("tidying", self.shop.still_owed())

    def test_tidying_is_owed_until_the_refactorer_has_read_the_last_scenario(self):
        self.shop.play_has("tester", "builder", "refactorer")
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.refactorer_will_suggest()
        self.assertEqual(self.shop.suggest(), 0, self.shop.output)

        self.shop.where()
        self.assertNotIn("tidying", self.shop.still_owed())

        self.shop.scenario_is_committed("cheques")
        self.shop.where()
        self.assertIn("tidying", self.shop.still_owed())

    def part_way(self):
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.scenario_is_red("cheques", "Pay by cheque")
        self.shop.agent_adds("cheques")

    def test_giving_up_is_its_own_step(self):
        self.part_way()
        self.shop.mainline_will_answer(201, said="recorded")

        self.assertEqual(self.shop.gives_up(), 0, self.shop.output)
        self.assertTrue(self.shop.said_mainline_has_it())

        self.assertEqual(self.shop.told_mainline_it_was_given_up(), {"step": "red", "left": ["scenario", "push"]})
        self.assertNotEqual(self.shop.where(), 0)
        self.assertIn("engine/pay.txt", self.shop.changed())

    def test_the_developer_is_asked_before_a_story_is_given_up(self):
        self.part_way()

        self.assertEqual(self.shop.runs_in_the_shell("mainline-cycle abandon"), "ask")

    def test_a_story_can_be_given_up_when_mainline_is_not_there(self):
        self.part_way()

        self.assertEqual(self.shop.gives_up(), 0, self.shop.output)
        self.assertFalse(self.shop.said_mainline_has_it())

        self.assertNotEqual(self.shop.where(), 0)

    def pushed(self, *play):
        self.shop.play_has(*play)
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")
        self.shop.pushes()

    def test_ending_is_refused_while_a_scenario_is_in_hand(self):
        self.part_way()

        self.assertNotEqual(self.shop.stop(), 0)

        self.assertEqual(self.shop.still_owed(), ["scenario", "push"])
        self.assertEqual(self.shop.where(), 0)

    def test_ending_is_refused_while_a_commit_is_not_pushed(self):
        self.shop.has_a_remote()
        self.shop.start(reports=True)
        self.shop.scenario_is_committed("cards")

        self.assertNotEqual(self.shop.stop(), 0)

        self.assertEqual(self.shop.still_owed(), ["push"])

    def test_ending_is_refused_when_the_checkout_lost_its_remote(self):
        self.pushed()
        self.shop.loses_its_remote()
        self.shop.mainline_will_answer(200, trunk="green")

        self.assertNotEqual(self.shop.stop(), 0)

        self.assertEqual(self.shop.still_owed(), ["push"])
        self.assertEqual(self.shop.where(), 0)

    def test_ending_is_refused_while_the_play_owes_tidying(self):
        self.pushed("tester", "builder", "refactorer")

        self.assertNotEqual(self.shop.stop(), 0)

        self.assertEqual(self.shop.still_owed(), ["tidying"])

    def test_ending_is_refused_while_the_play_owes_a_security_check(self):
        self.pushed("tester", "builder", "security")

        self.assertNotEqual(self.shop.stop(), 0)
        self.assertEqual(self.shop.still_owed(), ["security"])

        self.shop.security_will_find()
        self.assertEqual(self.shop.secure(), 0, self.shop.output)
        self.shop.mainline_will_answer(200, trunk="green")
        self.assertEqual(self.shop.stop(), 0, self.shop.output)

    def test_ending_is_refused_until_trunk_is_green(self):
        self.pushed()
        self.shop.mainline_will_answer(200, trunk="running")

        self.assertNotEqual(self.shop.stop(), 0)
        self.assertEqual(self.shop.still_owed(), ["trunk"])

        self.shop.mainline_will_answer(200, trunk="green")
        self.assertEqual(self.shop.stop(), 0, self.shop.output)
        self.assertNotEqual(self.shop.where(), 0)

    def test_ending_is_refused_when_mainline_cant_say_trunk_is_green(self):
        self.pushed()

        self.assertNotEqual(self.shop.stop(), 0)

        self.assertEqual(self.shop.still_owed(), ["trunk"])

    def test_no_green_trunk_is_owed_for_a_repo_whose_pipeline_mainline_doesnt_watch(self):
        self.pushed()
        self.shop.mainline_will_answer(200, trunk="unwatched")

        self.assertEqual(self.shop.stop(), 0, self.shop.output)

        self.assertNotEqual(self.shop.where(), 0)

    def test_mainline_is_asked_with_the_pass_of_the_newest_job(self):
        self.pushed("tester", "builder", "security")
        self.shop.jobs_now_carry("newer-pass.signed")
        self.shop.security_will_find()
        self.assertEqual(self.shop.secure(), 0, self.shop.output)
        self.shop.mainline_will_answer(200, trunk="green")

        self.assertEqual(self.shop.stop(), 0, self.shop.output)

        self.assertEqual(self.shop.pass_last_sent(), "newer-pass.signed")

    def test_a_pass_mainline_no_longer_takes_is_replaced_by_a_new_jobs(self):
        self.pushed()
        self.shop.mainline_will_answer(401, error="expired")
        self.assertNotEqual(self.shop.stop(), 0)
        self.assertEqual(self.shop.still_owed(), ["trunk"])

        self.shop.jobs_now_carry("newer-pass.signed")
        self.shop.mainline_will_answer(200, trunk="green")
        self.assertEqual(self.shop.where(with_a_new_job=True), 0, self.shop.output)

        self.assertEqual(self.shop.stop(), 0, self.shop.output)
        self.assertEqual(self.shop.pass_last_sent(), "newer-pass.signed")

    def test_a_new_job_from_another_mainline_doesnt_replace_the_storys_pass(self):
        self.pushed()
        self.shop.jobs_now_carry("other-mainlines-pass.signed")
        self.shop.jobs_now_come_from_mainlines_other_address()
        self.shop.mainline_will_answer(200, trunk="green")

        self.assertNotEqual(self.shop.where(with_a_new_job=True), 0)

        self.assertEqual(self.shop.stop(), 0, self.shop.output)
        sent = self.shop.sent_to_mainline()
        self.assertEqual((self.shop.pass_last_sent(), sent["url"]),
                         ("pass-for-one-run.signed", "https://mainline.dev/api/trunk"))

    def test_a_stop_that_will_be_refused_isnt_asked_about(self):
        self.part_way()

        self.assertIsNone(self.shop.runs_in_the_shell("mainline-cycle stop"))

    def test_a_step_of_the_developers_chained_after_one_that_needs_no_answer_is_asked_about(self):
        self.part_way()

        for after in ("drop", "abandon", "unfixed 1"):
            with self.subTest(after=after):
                self.assertEqual(self.shop.runs_in_the_shell(f"mainline-cycle stop; mainline-cycle {after}"), "ask")
                self.assertEqual(self.shop.runs_in_the_shell(f"mainline-cycle stop && mainline-cycle {after}"), "ask")

    def test_mainline_is_told_each_step_the_cycle_moves_to(self):
        self.shop.mainline_will_answer(200, said="recorded")
        self.shop.start(reports=True)

        self.shop.scenario_is_red("cards", "Pay by card")
        self.assertEqual(self.shop.step_mainline_was_told(), {"step": "red", "scenario": "Pay by card"})

        self.shop.agent_adds("cards")
        self.assertEqual(self.shop.built(), 0, self.shop.output)
        self.assertEqual(self.shop.step_mainline_was_told(), {"step": "passed", "scenario": "Pay by card"})

        self.assertEqual(self.shop.commit(), 0, self.shop.output)
        self.assertEqual(self.shop.step_mainline_was_told(), {"step": "ready"})

    def test_mainline_is_told_nothing_while_the_step_stays_where_it_was(self):
        self.shop.mainline_will_answer(200, said="recorded")
        self.shop.start(reports=True)
        self.shop.scenario_is_red("cards", "Pay by card")
        self.shop.mainline_will_answer(200, said="recorded")
        told = self.shop.times_mainline_was_told()

        self.shop.where()
        self.assertNotEqual(self.shop.commit(), 0)

        self.assertEqual(self.shop.times_mainline_was_told(), told)

    def test_an_older_plugin_is_told_to_update(self):
        self.shop.play_needs_a_newer_plugin()

        self.assertNotEqual(self.shop.start(reports=True), 0)

        self.assertTrue(self.shop.told_to_update())
        self.assertNotEqual(self.shop.where(), 0)

    def test_a_play_whose_version_cant_be_read_is_not_started(self):
        for written in ("2", 1.5, None):
            with self.subTest(written=written):
                self.shop.play_version_is_written(written)

                self.assertNotEqual(self.shop.start(reports=True), 0)

                self.assertNotEqual(self.shop.where(), 0)

    def test_a_job_from_a_mainline_that_names_no_steps_is_started(self):
        self.assertEqual(self.shop.start(reports=True), 0, self.shop.output)


if __name__ == "__main__":
    unittest.main()

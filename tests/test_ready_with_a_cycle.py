"""Mainline story CA9EA6B2: what the plugin tells Mainline of the cycle as its
agent says a story is ready for its walkthrough, or asks its person
something."""

import json
import shutil
import unittest

from drivers import Driver
from drivers.shop import OWN_STORY
from dsl.waiting import EVERY_APP

APP = "Claude Code"
PROBLEM = "Anyone can skip the till's sign-in"


class SaysReadyWithACycle(unittest.TestCase):
    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.app = self.driver._app(APP)
        self.state = self.driver._shop().room / "state" / "mainline"

    def told(self, **given):
        asks = self.app.about_to_call("ready_for_walkthrough", {"story_id": OWN_STORY, **given})
        said, _ = self.driver._run_hook(self.app, "PreToolUse", asks).communicate(timeout=5)
        return self.app.sent_on(json.loads(said)).get("agent_cycle")

    def test_only_the_plugin_says_how_the_cycle_is(self):
        self.assertIsNone(self.told(agent_cycle="owes"))
        self.driver.cycle_cant_close()

        self.assertEqual(self.told(agent_cycle="nothing"), "owes")

    def test_a_cycle_on_another_story_holds_nothing(self):
        self.driver.cycle_cant_close()

        self.assertIsNone(self.told(story_id="ffffffff-0000-4000-8000-000000000000"))
        self.assertIsNone(self.told(story_id=None))

    def test_a_cycle_that_owes_nothing_can_be_closed_so_it_holds_nothing(self):
        self.driver._shop().start()

        self.assertIsNone(self.told())

    def test_a_cycle_an_older_version_began_is_found_in_its_own_checkout(self):
        self.driver.cycle_cant_close()
        shutil.rmtree(self.state / "cycles")

        self.assertEqual(self.told(), "owes")

    def test_a_checkout_that_is_gone_and_a_note_that_cant_be_read_stop_nothing(self):
        self.driver.cycle_cant_close()
        (self.state / "cycles" / "0.json").write_text(json.dumps({"folder": str(self.state / "gone")}))
        (self.state / "cycles" / "1.json").write_text("{")
        self.driver.agent_says_ready(APP, from_another_repo=True)

        self.assertTrue(self.driver.mainline_is_told_the_cycle_still_owes())


class EndsWhileMainlineIsBusy(unittest.TestCase):
    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.shop = self.driver._shop()

    def test_mainline_is_told_again_that_the_cycle_has_ended(self):
        self.shop.start()
        before = self.shop.times_mainline_was_told()
        self.shop.mainline_is_busy_once()

        self.assertEqual(self.shop.stop(), 0, self.shop.output)
        self.assertEqual(self.shop.step_mainline_was_told(), {"step": "ended"})
        self.assertEqual(self.shop.times_mainline_was_told() - before, 2)

    def test_a_step_that_another_will_follow_is_not_told_again(self):
        self.shop.mainline_is_busy_once()
        self.shop.start()

        self.assertEqual(self.shop.times_mainline_was_told(), 1)


class AsksWhileAProblemIsUnsettled(unittest.TestCase):
    SAID = {"story_id": OWN_STORY, "reason": "Anyone can skip the till's sign-in. Ship it?", "options": ["Ship the sign-in hole", "No"]}

    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.driver.cycle_cant_close()
        self.shop = self.driver._shop()

    def asked(self, name):
        app = self.driver._app(name)
        said, _ = self.driver._run_hook(app, "PreToolUse", app.about_to_call("wait_for_person", self.SAID)).communicate(timeout=5)
        return app.sent_on(json.loads(said))

    def test_mainline_is_told_only_that_a_problem_needs_a_decision(self):
        self.shop.security_will_find(PROBLEM)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)

        for name in EVERY_APP:
            with self.subTest(app=name):
                sent = self.asked(name)

                self.assertIn("needs your decision", sent["reason"])
                self.assertNotIn("sign-in", json.dumps(sent))
                self.assertEqual(sent["story_id"], OWN_STORY)

    def test_a_question_is_sent_as_it_was_asked_when_no_problem_is_unsettled(self):
        for name in EVERY_APP:
            with self.subTest(app=name):
                sent = self.asked(name)

                self.assertEqual((sent["reason"], sent["options"]), (self.SAID["reason"], self.SAID["options"]))

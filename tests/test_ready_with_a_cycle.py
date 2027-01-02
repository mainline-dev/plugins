"""Mainline story CA9EA6B2: what the plugin tells Mainline of the cycle as its
agent says a story is ready for its walkthrough."""

import json
import shutil
import unittest

from drivers import Driver
from drivers.shop import OWN_STORY

APP = "Claude Code"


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

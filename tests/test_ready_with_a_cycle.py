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


class Writes(unittest.TestCase):
    """An agent writes to Mainline in its own words."""

    OTHER = "ffffffff-0000-4000-8000-000000000000"
    WRITES = {"leave_note": {"story_id": OWN_STORY, "kind": "security", "reason": PROBLEM},
              "record_heads_ups": {"story_id": OWN_STORY, "heads_ups": [{"heads_up": PROBLEM}]},
              "flag_story": {"story_id": OWN_STORY, "reason": PROBLEM},
              "record_refactorings_for_later": {"story_id": OWN_STORY, "refactorings": [{"reason": PROBLEM}]},
              "propose_story": {"title": PROBLEM, "why": PROBLEM}}

    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.driver.cycle_cant_close()
        self.shop = self.driver._shop()
        self.elsewhere = self.shop.room / "elsewhere"
        self.elsewhere.mkdir()

    def a_problem_is_found(self):
        self.shop.security_will_find(PROBLEM)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)

    def calls(self, name, tool, arguments, inside=None):
        """What the app is told as its agent calls the tool, as the app reads it."""
        app = self.driver._app(name)
        command = self.driver._as_run(app, "PreToolUse", 5)
        said, _ = self.driver._start(command, app.about_to_call(tool, arguments), inside=inside).communicate(timeout=5)
        return json.loads(said)

    def refused(self, said):
        return "deny" in (said.get("decision"), said.get("hookSpecificOutput", {}).get("permissionDecision"))


class WritesWhileAProblemIsUnsettled(Writes):
    def test_what_an_agent_writes_itself_is_held_until_the_problem_is_settled(self):
        self.a_problem_is_found()

        for name in EVERY_APP:
            for tool, arguments in self.WRITES.items():
                with self.subTest(app=name, tool=tool):
                    said = self.calls(name, tool, arguments)

                    self.assertTrue(self.refused(said), said)
                    self.assertIn("settled", json.dumps(said))
                    self.assertNotIn("sign-in", json.dumps(said))

    def test_it_is_sent_when_no_problem_is_unsettled(self):
        for name in EVERY_APP:
            for tool, arguments in self.WRITES.items():
                with self.subTest(app=name, tool=tool):
                    self.assertFalse(self.refused(self.calls(name, tool, arguments)))

    def test_naming_another_story_gets_nothing_through(self):
        self.a_problem_is_found()

        for name in EVERY_APP:
            with self.subTest(app=name):
                self.calls(name, "record_run_start", {"story_id": OWN_STORY})
                self.calls(name, "record_run_start", {"story_id": self.OTHER}, inside=self.elsewhere)
                note = self.calls(name, "leave_note", {**self.WRITES["leave_note"], "story_id": self.OTHER}, inside=self.elsewhere)
                asked = self.calls(name, "wait_for_person", {"story_id": self.OTHER, "reason": PROBLEM}, inside=self.elsewhere)

                self.assertTrue(self.refused(note), note)
                self.assertNotIn("sign-in", json.dumps(asked))

    def test_another_session_on_another_story_writes_as_it_did(self):
        self.a_problem_is_found()

        for name in EVERY_APP:
            with self.subTest(app=name):
                note = self.calls(name, "leave_note", {**self.WRITES["leave_note"], "story_id": self.OTHER}, inside=self.elsewhere)
                asked = self.calls(name, "wait_for_person", {"story_id": self.OTHER, "reason": "Blue or green?"}, inside=self.elsewhere)

                self.assertFalse(self.refused(note), note)
                self.assertIn("Blue or green?", json.dumps(asked))

    def test_an_app_that_names_no_session_is_held_too(self):
        self.a_problem_is_found()

        for name in EVERY_APP:
            with self.subTest(app=name):
                app = self.driver._app(name)
                says = {key: value for key, value in app.about_to_call("leave_note", self.WRITES["leave_note"]).items()
                        if key not in ("session_id", "sessionId", "conversationId")}
                said, _ = self.driver._run_hook(app, "PreToolUse", says).communicate(timeout=5)

                self.assertTrue(self.refused(json.loads(said or "{}")), said)


class WritesOnAStoryShippedWithAProblem(Writes):
    """What may still say a problem its person chose to ship as it is."""

    def setUp(self):
        super().setUp()
        self.a_problem_is_found()

    def asked_first(self, said):
        return "ask" in (said.get("decision"), said.get("hookSpecificOutput", {}).get("permissionDecision"))

    def nothing_of_it_goes_unasked(self):
        for name in EVERY_APP:
            self.calls(name, "record_run_start", {"story_id": OWN_STORY})
            for tool, arguments in self.WRITES.items():
                with self.subTest(app=name, tool=tool):
                    said = self.calls(name, tool, arguments, inside=self.elsewhere)

                    # Codex can't be told to ask its person.
                    self.assertTrue(self.refused(said) if name == "Codex" else self.asked_first(said), said)
            with self.subTest(app=name, tool="wait_for_person"):
                said = self.calls(name, "wait_for_person", {"story_id": OWN_STORY, "reason": PROBLEM, "options": [PROBLEM, "No"]},
                                  inside=self.elsewhere)

                sent = json.dumps(self.driver._app(name).sent_on(said))
                self.assertNotIn("sign-in", sent)
                self.assertNotIn("security", sent)

    def test_its_person_sees_what_is_sent_before_it_goes(self):
        self.assertEqual(self.shop.ships_unfixed(1), 0, self.shop.output)

        self.nothing_of_it_goes_unasked()
        said = self.calls("Claude Code", "leave_note", self.WRITES["leave_note"])
        self.assertIn(PROBLEM, said["hookSpecificOutput"]["permissionDecisionReason"])

    def test_it_goes_on_so_after_the_cycle_is_given_up(self):
        self.driver.gives_the_cycle_up()

        self.nothing_of_it_goes_unasked()

    def test_the_sessions_next_story_is_written_about_as_before(self):
        self.assertEqual(self.shop.ships_unfixed(1), 0, self.shop.output)
        self.driver.gives_the_cycle_up()
        for name in EVERY_APP:
            with self.subTest(app=name):
                self.calls(name, "record_run_start", {"story_id": OWN_STORY})
                self.calls(name, "record_run_start", {"story_id": self.OTHER})
                note = self.calls(name, "leave_note", {**self.WRITES["leave_note"], "story_id": self.OTHER})

                self.assertFalse(self.refused(note) or self.asked_first(note), note)


class NamesNoSession(unittest.TestCase):
    """An app whose hook says nothing of whose session it is."""

    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.driver.cycle_cant_close()
        self.shop = self.driver._shop()

    def sent(self, name, tool, arguments):
        """What the call goes with, as the plugin changed it, or None when
        the plugin leaves it as it is."""
        app = self.driver._app(name)
        says = {key: value for key, value in app.about_to_call(tool, arguments).items()
                if key not in ("session_id", "sessionId", "conversationId")}
        said, _ = self.driver._run_hook(app, "PreToolUse", says).communicate(timeout=5)
        return app.sent_on(json.loads(said)) if said else None

    def test_mainline_is_told_the_cycle_still_owes(self):
        for name in EVERY_APP:
            with self.subTest(app=name):
                sent = self.sent(name, "ready_for_walkthrough", {"story_id": OWN_STORY, "agent_cycle": "nothing"})

                self.assertEqual(sent, {"story_id": OWN_STORY, "agent_cycle": "owes"})

    def test_its_question_says_nothing_of_a_problem(self):
        self.shop.security_will_find(PROBLEM)
        self.assertEqual(self.shop.secure(), 0, self.shop.output)
        for name in EVERY_APP:
            with self.subTest(app=name):
                sent = self.sent(name, "wait_for_person", {"story_id": OWN_STORY, "reason": PROBLEM, "options": [PROBLEM, "No"]})

                self.assertIn("needs your decision", sent["reason"])
                self.assertNotIn("sign-in", json.dumps(sent))

    def test_any_other_call_is_left_as_it_is(self):
        for name in EVERY_APP:
            with self.subTest(app=name):
                self.assertIsNone(self.sent(name, "get_story", {"story_id": OWN_STORY}))

    def test_a_call_that_takes_its_persons_yes_is_still_asked_about(self):
        for name in ("Claude Code", "Antigravity", "Grok"):
            with self.subTest(app=name):
                app = self.driver._app(name)
                says = {key: value for key, value in app.about_to_call("agree_suite_command", {
                    "command": "make", "agent_cycle": "nothing"}).items() if key not in ("session_id", "sessionId", "conversationId")}
                said, _ = self.driver._run_hook(app, "PreToolUse", says).communicate(timeout=5)
                said = json.loads(said)

                self.assertIn("ask", (said.get("decision"), said.get("hookSpecificOutput", {}).get("permissionDecision")))

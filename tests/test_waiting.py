"""Mainline story DB39C200: what ends the plugin's wait for an answer, and
what doesn't."""

import json
import stat
import subprocess
import sys
import time
import unittest

from drivers import Driver

APP = "Claude Code"
# An app, which runs its hook and goes on running.
OPEN_APP = "import subprocess, sys; subprocess.run(sys.argv[1:], stdin=sys.stdin); sys.stdin.read()"


class WaitsForAnAnswer(unittest.TestCase):
    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
        self.driver.agent_asks(APP)
        self.shop = self.driver._shop()

    def waits(self):
        self.driver.agents_turn_ends(APP, None)
        self.assertTrue(self.driver.agent_is_waiting(APP))

    def times_asked(self):
        return len((self.shop.room / "waits.log").read_text().splitlines())

    def test_a_question_settled_elsewhere_has_the_agent_carry_on(self):
        self.waits()
        self.driver._now(APP, "settled")

        self.assertTrue(self.driver.agent_carries_on(APP))

    def test_mainline_out_of_reach_for_a_while_ends_no_wait(self):
        reached = self.shop.room / "bin" / "curl"
        away = reached.rename(self.shop.room / "curl-away")
        self.shop.mainline_is_not_there()
        self.driver.agents_turn_ends(APP, None)
        time.sleep(0.5)
        away.replace(reached)

        self.assertTrue(self.driver.agent_is_waiting(APP))

        self.driver.pick_an_answer(APP)

        self.assertTrue(self.driver.agent_carries_on(APP))

    def test_a_question_mainline_knows_nothing_of_is_not_waited_for(self):
        (self.shop.room / "questions.json").write_text("{}")
        self.driver.agents_turn_ends(APP, None)

        self.assertTrue(self.driver.agent_stops(APP))

    def test_the_next_turns_wait_takes_over_from_the_last(self):
        self.waits()
        first = self.driver._ended[APP]
        self.waits()

        self.assertEqual((first.communicate(timeout=5), first.returncode), (("", ""), 0))

        self.driver.pick_an_answer(APP)

        self.assertTrue(self.driver.agent_carries_on(APP))

    def test_a_wait_ends_with_its_app(self):
        app = self.driver._app(APP)
        command = self.driver._as_run(app, "Stop", 20)
        running = subprocess.Popen([sys.executable, "-c", OPEN_APP, "sh", "-c", command], stdin=subprocess.PIPE, text=True,
                                   cwd=self.shop.checkout, env=self.shop.around(), start_new_session=True)
        running.stdin.write(json.dumps(app.turn_over()))
        running.stdin.close()
        self.driver._ended[APP] = running
        self.assertTrue(self.driver.agent_is_waiting(APP))
        running.kill()
        running.wait()
        time.sleep(0.5)
        asked = self.times_asked()
        time.sleep(0.5)

        self.assertEqual(self.times_asked(), asked)

    def test_the_key_is_kept_where_only_the_developer_can_read_it(self):
        kept = [each for each in (self.shop.room / "state").rglob("*") if each.is_file()]

        self.assertEqual([stat.S_IMODE(each.stat().st_mode) for each in kept], [0o600])

    def test_grok_is_told_to_end_its_turn_when_no_answer_comes(self):
        self.driver.agent_asks("Grok")
        command = self.driver._as_run(self.driver._app("Grok"), "Stop", 1) + " --for 0.3"
        ran = subprocess.run(["sh", "-c", command], check=True, capture_output=True, text=True, cwd=self.shop.checkout,
                             env=self.shop.around())

        self.assertIn("End your turn", ran.stdout)

    def test_a_turn_the_person_cancels_in_antigravity_is_not_held(self):
        self.driver.agent_asks("Antigravity")
        app = self.driver._app("Antigravity")
        over = {**app.turn_over(), "terminationReason": "USER_CANCELED"}
        self.driver._ended["Antigravity"] = self.driver._run_hook(app, "Stop", over)

        self.assertTrue(self.driver.agent_stops("Antigravity"))


if __name__ == "__main__":
    unittest.main()

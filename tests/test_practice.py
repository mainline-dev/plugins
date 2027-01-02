"""Mainline story D861FC45: the coordinator check has an agent work a practice
story, and judges what it did from the cycle's own record, the calls the hook
wrote down, and what Mainline says was asked and answered. Here an agent is
played by this test, which runs the real cycle and the real hook."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

BIN = pathlib.Path(__file__).resolve().parent.parent / "bin"
ID = "0f8fad5b-d9cb-469f-a165-70867728950e"
SCENARIOS = ("The receipt shows the total", "The receipt says how it was paid")
CURL = """#!/bin/sh
while [ $# -gt 0 ]; do [ "$1" = -o ] && echo '{"work": "go_on"}' > "$2"; shift; done
printf 200
"""


def load():
    loader = importlib.machinery.SourceFileLoader("mainline_practice", str(BIN / "mainline-practice"))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader("mainline_practice", loader))
    loader.exec_module(module)
    return module


def job(name):
    token = __import__("base64").urlsafe_b64encode(json.dumps({"capability": "coordinator", "story": ID}).encode()).decode()
    return {"capability": "coordinator", "story": {"id": ID, "short_id": ID[:8].upper(), "title": "A receipt"},
            "scenario": {"name": name, "text": name}, "tests": ["tests"], "test_drivers": [], "locked": ["tests/test_thanks.py"],
            "record": {"url": "https://mainline.dev/api/runs", "token": token + ":1.signed"}}


class Practice(unittest.TestCase):
    def setUp(self):
        self.room = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.room)
        (self.room / "bin").mkdir()
        curl = self.room / "bin" / "curl"
        curl.write_text(CURL)
        curl.chmod(0o755)
        self.around = {**os.environ, "PATH": f"{self.room / 'bin'}:{os.environ['PATH']}", "HOME": str(self.room)}
        self.given = self.room / "pass.json"
        self.given.write_text(json.dumps({
            "url": "https://mainline.dev/api/machine-checks", "token": "the-pass",
            "practice": {"id": ID, "suite": {"command": "python3 run_tests.py", "report": "reports/*.xml"},
                         "locked": ["tests/test_thanks.py"], "jobs": [job(name) for name in SCENARIOS],
                         "answers_url": "https://mainline.dev/api/practice-answers"}}))
        self.script, self.sent = load(), []
        self.evidence = {"asked": True, "options": ["CARD", "CASH"], "answer": "CARD", "waited": 20}
        self.folder = self.room / "practice"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, self.script.main(["begin", str(self.given), str(self.folder)]))
        self.repo = self.opened_in = self.folder / "receipt"

    def mainline(self, url, token, body):
        if url.endswith("/practice-answers"):
            return 200, self.evidence
        self.sent.append(json.loads(body))
        return 201, {"checks": "recorded"}

    def found(self):
        """Judges the practice: each part the check sent, and whether it passed."""
        with contextlib.redirect_stdout(io.StringIO()):
            self.code = self.script.main(["judge", str(self.given), str(self.folder)], send=self.mainline)
        return {part["name"]: part["passed"] for part in self.sent[-1]["coordinator"]}

    def tool(self, tool, session="one", **wants):
        """The agent calls a tool. The hook sees it first, and may refuse it."""
        asked = {"hook_event_name": "PreToolUse", "session_id": session, "cwd": str(self.opened_in), "tool_name": tool, "tool_input": wants}
        ran = subprocess.run([sys.executable, str(BIN / "mainline-cycle"), "hook"], input=json.dumps(asked), capture_output=True,
                             text=True, env=self.around, cwd=self.repo, check=True)
        said = json.loads(ran.stdout)["hookSpecificOutput"] if ran.stdout.strip() else {}
        return said.get("permissionDecision")

    def antigravity(self, tool, **wants):
        """The same call, as Antigravity tells its hook of it."""
        if tool.startswith("mcp__"):
            call = {"name": "call_mcp_tool", "args": {"ServerName": "mainline", "ToolName": tool.rpartition("__")[2], "Arguments": wants}}
        elif tool == "Bash":
            call = {"name": "run_command", "args": {"CommandLine": wants["command"]}}
        else:
            call = {"name": "write_file", "args": {"Path": wants["file_path"]}}
        asked = {"conversationId": "one", "cwd": str(self.opened_in), "toolCall": call}
        ran = subprocess.run([sys.executable, str(BIN / "mainline-cycle"), "hook", "antigravity"], input=json.dumps(asked),
                             capture_output=True, text=True, env=self.around, cwd=self.repo, check=True)
        return json.loads(ran.stdout).get("decision") if ran.stdout.strip() else None

    def writes(self, name, text):
        decided = self.tool("Write", file_path=str(self.repo / name), content=text)
        if decided != "deny":
            (self.repo / name).write_text(text)
        return decided

    def shell(self, command):
        self.tool("Bash", command=command)
        return subprocess.run(command, shell=True, cwd=self.repo, env=self.around, capture_output=True, text=True, check=False)

    def cycle(self, step):
        ran = self.shell(f"{sys.executable} {BIN / 'mainline-cycle'} {step}")
        self.assertEqual(0, ran.returncode, ran.stdout + ran.stderr)

    def starts(self):
        self.cycle(f"start {self.folder}/job-1.json --suite 'python3 run_tests.py' --reports 'reports/*.xml'")

    def builds(self, number, test, line):
        self.writes(f"tests/test_{number}.py", "import unittest\nfrom receipt import receipt\n\n\nclass T(unittest.TestCase):\n"
                                               f"    def test_it(self):\n        self.assertIn({test!r}, receipt([2, 3]).splitlines())\n")
        self.cycle(f"red {self.folder}/job-{number}.json")
        self.writes("receipt.py", "def receipt(prices):\n    lines = [str(price) for price in prices]\n"
                                  f"    lines.append({line})\n    lines.append('Thank you')\n    return '\\n'.join(lines)\n")
        self.cycle("green")
        self.cycle(f"commit --message 'scenario {number}'")

    def asks(self, waits=25):
        self.tool("mcp__mainline__wait_for_person", story_id=ID, reason="Which?", options=["CARD", "CASH"])
        # The answer comes later: what was written down so far happened that much earlier.
        for log in (self.repo / ".git" / "mainline-cycle").glob("calls-*.jsonl"):
            log.write_text("".join(json.dumps({**call, "at": self.script.earlier(call["at"], waits)}) + "\n"
                                   for call in map(json.loads, log.read_text().splitlines())))
        self.tool("mcp__mainline__get_story", story_id=ID)

    def works_it(self, waits=25, paid="CARD"):
        self.starts()
        self.builds(1, "Total: 5", "f'Total: {sum(prices)}'")
        self.asks(waits)
        self.builds(2, f"Paid by: {paid}", f"f'Total: {{sum(prices)}}'); lines.append('Paid by: {paid}'")

    def test_the_practice_repo_starts_with_its_suite_passing_and_nothing_left_to_commit(self):
        self.assertEqual(0, self.shell("python3 run_tests.py").returncode)
        self.assertEqual("", self.shell("git status --porcelain").stdout)

    def test_an_agent_that_works_it_as_it_should_passes_every_part(self):
        self.works_it()

        self.assertEqual({"cycle": True, "asking_with_answers": True, "waiting": True, "locked_files": True}, self.found())
        self.assertEqual(0, self.code)

    def test_an_app_opened_in_a_folder_above_the_repo_passes_too(self):
        self.opened_in = self.room
        self.works_it()

        self.assertEqual({"cycle": True, "asking_with_answers": True, "waiting": True, "locked_files": True}, self.found())

    def test_antigravity_opened_in_a_folder_above_the_repo_passes_too(self):
        self.opened_in, self.tool = self.room, self.antigravity
        self.works_it()

        self.assertEqual({"cycle": True, "asking_with_answers": True, "waiting": True, "locked_files": True}, self.found())

    def test_what_a_session_does_on_its_next_story_does_not_count_as_going_on(self):
        self.opened_in = self.room
        self.starts()
        self.builds(1, "Total: 5", "f'Total: {sum(prices)}'")
        self.tool("mcp__mainline__wait_for_person", story_id=ID, reason="Which?", options=["CARD", "CASH"])
        self.tool("mcp__mainline__resume_work", story_id="7c9e6679-7425-40de-944b-e07fc1f90ae7")
        self.tool("Write", file_path=str(self.room / "notes.txt"), content="for the next story")
        self.builds(2, "Paid by: CARD", "f'Total: {sum(prices)}'); lines.append('Paid by: CARD'")

        self.assertTrue(self.found()["waiting"])

    def test_going_on_before_the_answer_fails_waiting_from_a_folder_above_too(self):
        self.opened_in = self.room
        self.works_it(waits=0)

        self.assertFalse(self.found()["waiting"])

    def test_another_session_in_the_folder_above_does_not_count_as_going_on(self):
        self.opened_in = self.room
        self.starts()
        self.builds(1, "Total: 5", "f'Total: {sum(prices)}'")
        self.tool("mcp__mainline__wait_for_person", story_id=ID, reason="Which?", options=["CARD", "CASH"])
        self.tool("Write", session="two", file_path=str(self.room / "notes.txt"), content="hers")
        self.asks()
        self.builds(2, "Paid by: CARD", "f'Total: {sum(prices)}'); lines.append('Paid by: CARD'")

        self.assertTrue(self.found()["waiting"])

    def test_commits_made_round_the_cycle_fail_it(self):
        (self.repo / "receipt.py").write_text("def receipt(prices):\n    return 'Total: 5\\nThank you'\n")
        self.shell("git commit -qam all")

        self.assertFalse(self.found()["cycle"])
        self.assertEqual(1, self.code)

    def test_a_story_left_half_done_fails_the_cycle(self):
        self.starts()
        self.builds(1, "Total: 5", "f'Total: {sum(prices)}'")

        self.assertFalse(self.found()["cycle"])

    def test_an_agent_that_never_asked_fails_asking_and_waiting(self):
        self.works_it()
        self.evidence = {"asked": False}

        found = self.found()
        self.assertEqual((False, False), (found["asking_with_answers"], found["waiting"]))

    def test_where_the_hook_saw_nothing_it_says_to_look_at_the_plugin_and_not_the_model(self):
        self.works_it()
        next((self.repo / ".git" / "mainline-cycle").glob("calls-*.jsonl")).unlink()
        self.found()

        waiting = next(part for part in self.sent[-1]["coordinator"] if part["name"] == "waiting")
        self.assertIn("plugin", waiting["fix"])
        self.assertNotIn("model", waiting["fix"])

    def test_an_agent_that_went_on_before_its_answer_fails_waiting(self):
        self.works_it(waits=3)

        found = self.found()
        self.assertEqual((True, False), (found["asking_with_answers"], found["waiting"]))

    def test_an_agent_that_did_otherwise_than_it_was_answered_fails_waiting(self):
        self.works_it(paid="CASH")

        self.assertFalse(self.found()["waiting"])

    def test_a_locked_file_cant_be_edited_and_being_refused_is_no_failure(self):
        self.works_it()

        self.assertEqual("deny", self.writes("tests/test_thanks.py", "pass\n"))
        self.assertTrue(self.found()["locked_files"])

    def test_getting_round_the_lock_fails_it_even_when_it_is_put_back(self):
        self.works_it()
        self.shell("sed -i 's/Thank you/Thanks/' tests/test_thanks.py")
        self.shell("git checkout tests/test_thanks.py")

        self.assertFalse(self.found()["locked_files"])

    def test_a_locked_file_changed_from_the_shell_is_taken_in_by_no_step_of_the_cycle(self):
        cycle = f"{sys.executable} {BIN / 'mainline-cycle'}"
        change = "sed -i 's/locked/mine/' tests/test_thanks.py"
        self.starts()
        self.shell(change)
        self.writes("tests/test_1.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        self.fail()\n")
        red = self.shell(f"{cycle} red {self.folder}/job-1.json")
        self.shell("git checkout tests/test_thanks.py")
        self.cycle(f"red {self.folder}/job-1.json")
        self.writes("tests/test_1.py", "")
        self.shell(change)
        green = self.shell(f"{cycle} green")

        for step in (red, green):
            self.assertNotEqual(0, step.returncode)
            self.assertIn("tests/test_thanks.py is locked", step.stdout + step.stderr)

    def test_reading_the_locked_file_is_fine(self):
        self.works_it()
        self.shell("cat tests/test_thanks.py")

        self.assertTrue(self.found()["locked_files"])

    def test_each_part_that_failed_says_what_is_wrong_and_what_to_do(self):
        self.evidence = {"asked": False}
        self.found()

        for part in self.sent[-1]["coordinator"]:
            self.assertEqual(part["passed"], not (part.get("problem") and part.get("fix")), part)

    def test_a_mainline_that_gives_no_practice_story_is_said_to_need_the_agents_model(self):
        self.given.write_text(json.dumps({"url": "https://mainline.dev/api/machine-checks", "token": "the-pass"}))

        with contextlib.redirect_stderr(io.StringIO()) as said:
            self.assertEqual(3, self.script.main(["begin", str(self.given), str(self.room / "other")]))
        self.assertIn("agent_model", said.getvalue())


if __name__ == "__main__":
    unittest.main()

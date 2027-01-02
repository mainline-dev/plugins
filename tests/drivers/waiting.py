"""How the steps in tests/dsl/waiting.py do their work: each app's hooks are
run by the command its plugin names, with what the app would give them."""

import json
import pathlib
import re
import signal
import subprocess
import time

from drivers.shop import OWN_STORY, Shop

PLUGINS = pathlib.Path(__file__).resolve().parent.parent.parent / "plugins"
LONGEST = 20  # seconds a test waits for the plugin before it gives up

# Stands in for curl, and for what Mainline answers a plugin that asks about
# the question its key was sent with.
MAINLINE = """#!/usr/bin/env python3
import json, os, pathlib, sys
room, given = pathlib.Path(os.environ["ROOM"]), sys.argv[1:]
if not given[-1].endswith("/api/waits"):
    sys.exit(7)
def after(flag, starts=""):
    return [given[at + 1] for at, each in enumerate(given[:-1]) if each == flag and given[at + 1].startswith(starts)][0]
key = pathlib.Path(after("-H", "@")[1:]).read_text().strip().removeprefix("Authorization: Bearer ")
story = json.loads(pathlib.Path(after("--data-binary")[1:]).read_text())["story_id"]
asked = json.loads((room / "questions.json").read_text()).get(key)
with open(room / "waits.log", "a") as log:
    log.write(key + "\\n")
pathlib.Path(after("-o")).write_text(json.dumps(asked if asked and story == "STORY" else {"wait": "unknown"}))
print(200, end="")
""".replace("STORY", OWN_STORY)


def put(path, text):
    new = path.with_suffix(".new")
    new.write_text(text)
    new.replace(path)


class ClaudeCode:
    hooks = PLUGINS / "claude" / "mainline" / "hooks" / "hooks.json"
    root = "${CLAUDE_PLUGIN_ROOT}"

    def __init__(self):
        self.session = "session-claude"

    def read(self, event):
        return json.loads(self.hooks.read_text())["hooks"].get(event, [])

    def hook(self, event):
        """The command hook the plugin has for the event, or None."""
        return next((hook for each in self.read(event) for hook in each["hooks"]), None)

    def checks_as_the_turn_ends(self):
        """The Stop hooks the app waits for before the turn is over."""
        return [hook for each in self.read("Stop") for hook in each["hooks"] if not hook.get("asyncRewake")]

    def held_with(self, code, out):
        """Why a hook the app waits for keeps the turn from ending, or None."""
        said = json.loads(out) if code == 0 and out else {}
        return said.get("reason") if said.get("decision") == "block" else None

    def about_to_call(self, tool, arguments):
        return {"hook_event_name": "PreToolUse", "session_id": self.session,
                "tool_name": f"mcp__plugin_mainline_mainline__{tool}", "tool_input": arguments}

    def sent_on(self, said):
        return said["hookSpecificOutput"]["updatedInput"]

    def turn_over(self):
        return {"hook_event_name": "Stop", "session_id": self.session, "stop_hook_active": False}

    def carries_on_with(self, hook, code, out, err):
        """A background hook of Claude Code's wakes the session by ending
        with 2, and Claude is shown its errors."""
        return err if hook.get("asyncRewake") and code == 2 else None


class Codex(ClaudeCode):
    hooks = PLUGINS / "codex" / "mainline" / "hooks" / "hooks.json"
    root = "${PLUGIN_ROOT}"

    def __init__(self):
        self.session = "session-codex"

    def carries_on_with(self, hook, code, out, err):
        """Codex waits for the hook, then takes a block's reason as its
        agent's next prompt."""
        said = json.loads(out) if code == 0 and out else {}
        return said.get("reason") if said.get("decision") == "block" and not hook.get("async") else None


class Antigravity:
    hooks = PLUGINS / "antigravity" / "mainline" / "hooks.json"
    root = "."
    session = "conversation-1"

    def hook(self, event):
        """Antigravity lists a Stop hook straight under its event, and groups
        those on a tool call."""
        for each in json.loads(self.hooks.read_text())["mainline-cycle"].get(event, []):
            return each["hooks"][0] if event == "PreToolUse" else each if "command" in each else None
        return None

    def about_to_call(self, tool, arguments):
        return {"hookEventName": "PreToolUse", "conversationId": self.session,
                "toolCall": {"name": "call_mcp_tool", "args": {"ServerName": "mainline", "ToolName": tool, "Arguments": arguments}}}

    def sent_on(self, said):
        return said["overwrite"]["Arguments"]

    def turn_over(self):
        return {"hookEventName": "Stop", "conversationId": self.session, "terminationReason": "NO_TOOL_CALL", "fullyIdle": True,
                "continuationActive": False}

    def carries_on_with(self, hook, code, out, err):
        said = json.loads(out) if code == 0 and out else {}
        return said.get("reason") if said.get("decision") == "continue" else None


class Grok(ClaudeCode):
    """No hook of Grok's is said to have its agent carry on, so its agent runs
    the wait itself, when the plugin's skills tell it to."""

    hooks = PLUGINS / "grok" / "mainline" / "hooks" / "hooks.json"
    root = "${GROK_PLUGIN_ROOT}"
    skills = ("work-a-story", "work-with-specialists")

    def about_to_call(self, tool, arguments):
        return {"hookEventName": "PreToolUse", "sessionId": "session-grok", "toolName": f"mainline__{tool}", "toolInput": arguments}

    def hook(self, event):
        if event != "Stop":
            return super().hook(event)
        told = [(PLUGINS / "grok" / "mainline" / "skills" / each / "SKILL.md").read_text() for each in self.skills]
        return {"command": f"{self.root}/scripts/mainline-cycle wait grok"} if all("`mainline-cycle wait grok`" in each for each in told) else None

    def turn_over(self):
        return {}

    def carries_on_with(self, hook, code, out, err):
        """What a command its agent ran printed."""
        return out if code == 0 else None


APPS = {"Claude Code": ClaudeCode, "Codex": Codex, "Antigravity": Antigravity, "Grok": Grok}


class WaitingDriver:
    def _shop(self):
        if not hasattr(self, "_waiting_shop"):
            self._waiting_shop = shop = Shop()
            self.to_close.append(shop)
            shop._script(shop.room / "bin" / "curl", MAINLINE)
            (shop.room / "questions.json").write_text("{}")
            self._apps, self._keys, self._ended, self._asked = {}, {}, {}, 0
            self._said, self._checks = {}, {}
            self.to_close.insert(0, type("Waits", (), {"close": staticmethod(self._end_waits)})())
        return self._waiting_shop

    def _end_waits(self):
        for ran in [*self._ended.values(), *(each for checks in self._checks.values() for each in checks)]:
            if ran.poll() is None:
                subprocess.os.killpg(ran.pid, signal.SIGKILL)
            ran.communicate()

    def _app(self, name):
        self._shop()
        return self._apps.setdefault(name, APPS[name]())

    def _as_run(self, app, event, seconds):
        """The command of the plugin's hook for the event, from the shop's
        copy of the scripts. A wait asks often, and lasts these seconds."""
        return self._command(app, event, app.hook(event), seconds)

    def _command(self, app, event, hook, seconds):
        command = hook["command"].replace(f"{app.root}/scripts/", f"{self._shop().room}/bin/")
        if "mainline-cycle\" wait" in command or "mainline-cycle wait" in command:
            command = re.sub(r" --for \d+", f" --for {seconds}", command) + " --every 0.1"
        return command

    def _run_hook(self, app, event, given, seconds=LONGEST):
        """Starts the hook the plugin has for the event, as the app would."""
        if app.hook(event) is None:
            return None
        return self._start(self._as_run(app, event, seconds), given)

    def _start(self, command, given, inside=None):
        shop = self._shop()
        ran = subprocess.Popen(["sh", "-c", command], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, cwd=inside or shop.checkout, env=shop.around(), start_new_session=True)
        ran.stdin.write(json.dumps({"cwd": str(inside or shop.checkout), **given}))
        ran.stdin.close()
        ran.stdin = None
        return ran

    def _mainline_has(self, key, **said):
        questions = self._shop().room / "questions.json"
        # Whole or not at all, as the plugin may be asking as this is written.
        put(questions, json.dumps({**json.loads(questions.read_text()), key: said}))

    def agent_asks(self, name):
        app = self._app(name)
        asks = app.about_to_call("wait_for_person", {"story_id": OWN_STORY, "reason": "Which?", "options": ["A", "B"]})
        said, _ = self._run_hook(app, "PreToolUse", asks).communicate(timeout=LONGEST)
        self._keys[name] = app.sent_on(json.loads(said)).get("agent_wait_key")
        self._asked += 1
        self._mainline_has(self._keys[name], wait="waiting", question=f"question-{self._asked}")

    def agent_asks_in_vain(self, name):
        """The plugin sends the question on, and Mainline keeps none of it."""
        app = self._app(name)
        self._run_hook(app, "PreToolUse", app.about_to_call("wait_for_person", {"story_id": OWN_STORY, "reason": "Which?"})).communicate(timeout=LONGEST)

    def mainline_goes_away(self):
        self._shop().mainline_is_not_there()

    def cycle_cant_close(self):
        shop = self._shop()
        shop.suite_is_loud("junit")
        shop.play_has("security")
        shop.start(reports=True)
        shop.scenario_is_committed("cards")

    def gives_the_cycle_up(self):
        assert self._shop()._run("abandon") == 0, self._shop().output

    def agent_says_ready(self, name, from_another_repo):
        app, other = self._app(name), self._shop().room / "another-repo"
        if not other.exists():
            subprocess.run(["git", "init", "-q", str(other)], check=True)
        says = app.about_to_call("ready_for_walkthrough", {"story_id": OWN_STORY})
        said, _ = self._start(self._as_run(app, "PreToolUse", LONGEST), says,
                              inside=other if from_another_repo else None).communicate(timeout=LONGEST)
        self._told = app.sent_on(json.loads(said))

    def mainline_is_told_the_cycle_still_owes(self):
        return self._told.get("agent_cycle") == "owes"

    def _now(self, name, wait):
        asked = json.loads((self._shop().room / "questions.json").read_text())[self._keys[name]]
        self._mainline_has(self._keys[name], **{**asked, "wait": wait})

    def pick_an_answer(self, name):
        self._now(name, "answered")

    def agents_turn_ends(self, name, waits_at_most):
        app = self._app(name)
        over = {**app.turn_over(), **({"last_assistant_message": self._said[name]} if name in self._said else {})}
        ran = self._run_hook(app, "Stop", over, waits_at_most or LONGEST)
        # Every other check the app makes, each beside the wait.
        self._checks[name] = [self._start(self._command(app, "Stop", hook, LONGEST), over)
                              for hook in getattr(app, "checks_as_the_turn_ends", list)() if hook != app.hook("Stop")]
        if ran:
            self._ended[name] = ran

    def agent_works_a_story(self, name):
        app = self._app(name)
        self._run_hook(app, "PreToolUse", app.about_to_call("start_story", {"story_id": OWN_STORY})).communicate(timeout=LONGEST)

    def agent_says(self, words, name):
        self._app(name)
        self._said[name] = words

    def _held_with(self, name):
        """What keeps the agent's turn from ending, or None. A check still
        waiting for an answer in Mainline holds it with nothing to say."""
        app = self._app(name)
        for ran in self._checks[name] or [self._ended[name]]:
            try:
                out, _ = ran.communicate(timeout=3)
            except subprocess.TimeoutExpired:
                continue
            if app.held_with(ran.returncode, out):
                return app.held_with(ran.returncode, out)
        return None

    def agents_turn_is_held(self, name):
        return self._held_with(name) is not None

    def agent_is_sent_to_say_why_not(self, name):
        return "Not in Mainline:" in (self._held_with(name) or "")

    def agent_is_sent_to_ask_in_mainline(self, name):
        told = self._held_with(name) or ""
        return "wait_for_person" in told and OWN_STORY in told

    def agent_is_waiting(self, name):
        """Gives the plugin time to ask Mainline at least twice."""
        ran, log = self._ended.get(name), self._shop().room / "waits.log"
        def times():
            return log.read_text().splitlines().count(self._keys[name]) if log.exists() else 0

        before = times()
        until = time.monotonic() + LONGEST
        while ran and ran.poll() is None and time.monotonic() < until:
            if times() >= before + 2:
                return True
            time.sleep(0.05)
        return False

    def agent_carries_on(self, name):
        ran = self._ended.get(name)
        if not ran:
            return False
        out, err = ran.communicate(timeout=LONGEST)
        told = self._app(name).carries_on_with(self._app(name).hook("Stop"), ran.returncode, out, err)
        return bool(told) and OWN_STORY in told and "get_story" in told

    def agent_stops(self, name):
        """A plugin with nothing to wait for is done well before it would
        have asked Mainline again. A line for the person alone holds nothing."""
        ran = self._ended.get(name)
        try:
            out, err = ran.communicate(timeout=3) if ran else ("", "")
        except subprocess.TimeoutExpired:
            return False
        says_only_to_the_person = not out or set(json.loads(out)) == {"systemMessage"}
        return (ran.returncode if ran else 0, says_only_to_the_person, err) == (0, True, "")

    def can_type_while_it_waits(self, name):
        """An app holds what is typed until its hooks are done, but for one it
        runs in the background."""
        return self._app(name).hook("Stop").get("asyncRewake") is True

    def answer_in_the_app(self, name):
        self._now(name, "over")

"""What the tests of bin/mainline-cycle say and see. Git is real. The launcher
is stood in for by a script that does what a test tells the specialist to do.

The made-up shop keeps its code in engine/, its tests in checks/, and runs
them with ./suite, which passes when every check does."""

import ast
import base64
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

TOP = pathlib.Path(__file__).resolve().parent.parent.parent
CYCLE = TOP / "bin" / "mainline-cycle"
# How a patch of Codex's names what it does to a file.
CODEX_SAYS = {"added": "Add", "updated": "Update", "deleted": "Delete"}
CODEX_HOOKS = TOP / "plugins" / "codex" / "mainline" / "hooks" / "hooks.json"
# What the developer sets for the plugin to name their machine.
MACHINE_NAME = "MAINLINE_MACHINE_NAME"
# The full ID of the story ABC12345, as Mainline has it in a pass.
OWN_STORY = "abc12345-0000-4000-8000-000000000000"

LAUNCHER = """#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys
room = pathlib.Path(os.environ["ROOM"])
job = json.load(open(sys.argv[1]))
given = sys.argv[2:]
linter = None
if "--linter" in given:
    at = given.index("--linter")
    linter = given[at + 1]
    del given[at:at + 2]
lint = open(given[1]).read() if given[:1] == ["--lint"] else None
failure = open(given[1]).read() if given[:1] == ["--failure"] else None
note = open(given[0]).read() if given and lint is None and failure is None else None
with open(room / "runs.jsonl", "a") as runs:
    runs.write(json.dumps({"capability": job["capability"], "job": job, "note": note, "lint": lint, "failure": failure,
                           "linter": linter}) + "\\n")
broke, outcome, status = False, "finished", 1
waiting = sorted((room / "turns").glob(job["capability"] + "-*"))
if waiting:
    turn = waiting[0].read_text()
    waiting[0].unlink()
    if turn.startswith("is cut short"):
        first, _, turn = turn.partition("\\n")
        how = json.loads(first.removeprefix("is cut short") or "{}")
        outcome = how.get("saying", "stopped: the model was cut short (max_output_tokens)")
        status = how.get("exit", 1)
    if turn == "breaks its job":
        broke = True
        turn = "echo 'takes nothing' > engine/pay.txt"
    subprocess.run(["sh", "-c", turn], check=True)
print("  working")
answers = room / (job["capability"] + ".json")
more = json.loads(answers.read_text()) if answers.exists() else {}
print(json.dumps({"capability": job["capability"], "outcome": outcome, "model": "claude-opus-5-5",
                  "cost_usd": 0.2, "seconds": 30, "specialist": "0.1.0", "sdk": "0.2.190",
                  "said": "Said by the " + job["capability"], **more}))
if broke:
    sys.exit("The run changed something its job does not allow.")
sys.exit(status if outcome != "finished" else 0)
"""

SUITE = """#!/bin/sh
echo suite >> "$ROOM/order"
for check in checks/*.sh; do sh "$check" || { echo "FAILED $check"; exit 1; }; done
echo "all passed"
"""

# Runs every check, says which failed the way its runner does, then goes on
# about others that passed for longer than anyone is shown.
LOUD_SUITE = """#!/usr/bin/env python3
import os, pathlib, subprocess, sys
from xml.sax.saxutils import quoteattr, escape
room = pathlib.Path(os.environ["ROOM"])
open(room / "order", "a").write("suite\\n")
meanwhile = room / "while the suite runs"
if meanwhile.exists():
    happens = meanwhile.read_text()
    meanwhile.unlink()
    subprocess.run(["sh", "-c", happens], check=True, capture_output=True)
failed = []
if (room / "database is down").exists():
    sys.exit("no database")
checks = sorted(check for check in pathlib.Path("checks").glob("*.sh") if check.stem != "LEFT_OUT")
skipped = [check for check in checks if check.stem == "SKIPPED"]
by_test = BY_TEST
tests = [(check, name) for check in checks if check not in skipped for name in by_test.get(str(check), [check.stem])]
numbers = {}
if "NUMBERS" == "numbered":  # as minitest does: each test its group still holds, by its place there, that check's first
    tests = [(check, name) for check, name in tests if str(check) not in by_test or f'"{name}"' in check.read_text()]
    numbers = {test: f"test_{number:04d}_" for number, test in enumerate(sorted(tests, key=lambda test: str(test[0]) not in by_test), 1)}
for check in checks:
    said = subprocess.run(["sh", "-n", str(check)], capture_output=True, text=True)
    if said.returncode:
        sys.exit(said.stderr)
for check, name in tests:
    ran = subprocess.run(["sh", str(check), name], capture_output=True, text=True)
    if ran.returncode:
        failed.append((check, name, (ran.stdout + ran.stderr).strip() or "no"))
if "RUNNER" == "minitest":
    for number, (check, name, why) in enumerate(failed, 1):
        print(f"  {number}) Failure:\\nTill#test_0001_{name} [{check}:1]:\\n{why}\\n")
    print(f"{len(checks)} runs, {len(checks)} assertions, {len(failed)} failures, 0 errors, 0 skips")
if "RUNNER" == "junit" and not (room / "no report").exists():
    cases = "".join(f"<testcase classname='Till' name={quoteattr(numbers.get((c, name), '') + name)} file={quoteattr(str(c))}>"
                    f"<failure message='refused'>{escape(why)}</failure></testcase>" for c, name, why in failed)
    cases += "".join(f"<testcase classname='Till' name={quoteattr(c.stem)}><skipped/></testcase>" for c in skipped)
    cases += "".join(f"<testcase classname='Till' name={quoteattr(numbers.get((c, name), '') + name)}/>" for c, name in tests
                     if (c, name) not in [each[:2] for each in failed])
    (room / "reports").mkdir(exist_ok=True)
    (room / "reports" / "till.xml").write_text(
        f"<testsuites><testsuite><testcase classname='Till' name='fine'/>{cases}</testsuite></testsuites>")
if not failed:
    at = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout
    (room / "suite passed on").write_text(at)
for number in range(400):
    print(f"worker 2 passed test {number}")
sys.exit(bool(failed))
"""


# Where the stand-ins for curl note what the cycle sent: the steps it tells
# Mainline it has moved to, and how many commands were left, apart from what it sends for an answer.
NOTES = """case "$*" in *"/api/cycle-mends")
  echo "$*" >> "$ROOM/asked-mends.log"
  out=""; last=""
  for each in "$@"; do
    [ "$last" = "-o" ] && out="$each"
    [ "$last" = "-H" ] && case "$each" in @*) cat "${each#@}" >> "$ROOM/asked-mends.headers" ;; esac
    last="$each"
  done
  [ -f "$ROOM/team-mends" ] || exit 7
  cat "$ROOM/team-mends" > "$out"
  printf 200
  exit 0 ;;
esac
case "$*" in *"/api/cycle-steps") notes="$ROOM/steps" ;; *"/api/left-to-app") notes="$ROOM/left" ;; *"/api/mended") notes="$ROOM/mended" ;; *) notes="$ROOM/curl" ;; esac
echo "$*" >> "$notes.log"
"""
# Notes what the cycle sent, and answers as Mainline would.
CURL = """#!/bin/sh
""" + NOTES + """out=""
before=""
while [ $# -gt 0 ]; do
  case "$1" in
    -H) case "$2" in @*) cat "${2#@}" >> "$notes.headers" ;; *) echo "$2" >> "$notes.headers" ;; esac; shift ;;
    --data-binary) cat "${2#@}" > "$notes.body"; { cat "${2#@}"; echo; } >> "$notes.bodies"; shift ;;
    -o) out="$2"; shift ;;
    -w|--max-time|-X) shift ;;
    -*) ;;
    *) before="$1" ;;
  esac
  shift
done
echo "$before" > "$notes.url"
[ -n "$out" ] && echo 'SAID' > "$out"
printf STATUS
"""


# An agent's app, standing in for another session: it runs each command it
# is handed, and stays open until it is killed.
APP = """import json, subprocess, sys
for line in sys.stdin:
    asked = json.loads(line)
    ran = subprocess.run(asked["words"], check=False, cwd=asked["cwd"], env=asked["env"], capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    print(json.dumps([ran.returncode, ran.stdout + ran.stderr]), flush=True)
"""


class Shop:
    """A developer's checkout, and a story worked in it."""

    def __init__(self):
        self.room = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.checkout = self.room / "checkout"
        for folder in ("bin", "turns", "checkout/checks", "checkout/engine"):
            (self.room / folder).mkdir(parents=True)
        if CYCLE.exists():
            shutil.copy(CYCLE, self.room / "bin" / "mainline-cycle")
        self._script(self.room / "bin" / "mainline-specialist", LAUNCHER)
        self._script(self.checkout / "suite", SUITE)
        self.write("checks/cash.sh", "grep -q cash engine/pay.txt\n")
        self.write("engine/pay.txt", "takes cash\n")
        self.git("init", "-q", "-b", "master")
        self.git("config", "user.email", "dev@example.com")
        self.git("config", "user.name", "Dev")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")
        self.first = self.head()
        self.turns = 0
        self.jobs = 0
        self.app, self.apps = None, []
        self.elsewhere = False
        self.play = ()
        self.cycle_needed = 1
        self.mends = None
        self.job_pass = "pass-for-one-run.signed"
        self.mainline = "https://mainline.dev"
        self.code, self.output = None, ""
        # The agent running these tests says nothing of itself or of its
        # machine, and Codex's settings are the shop's own.
        self.surroundings = {name: value for name, value in os.environ.items()
                             if name not in ("MAINLINE_AGENT", MACHINE_NAME)
                             and not name.startswith(("CODEX_", "ANTIGRAVITY_", "GROK_"))}
        self.surroundings["CODEX_HOME"] = str(self.room / "codex")
        # What the plugin keeps on this machine is the shop's own too.
        self.surroundings["XDG_STATE_HOME"] = str(self.room / "state")
        # No test reaches the real Mainline.
        self.mainline_is_not_there()

    def close(self):
        for app in self.apps:
            app.kill()
            app.wait()
            app.stdin.close()
            app.stdout.close()
        shutil.rmtree(self.room)

    # Which session the main agent works from. The first is the test's own process.

    def from_another_session(self):
        """What the main agent does from now on comes from another session,
        in an app of its own that stays open."""
        self.app = subprocess.Popen([sys.executable, "-c", APP], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.apps.append(self.app)

    def from_the_first_session(self):
        """What the main agent does from now on comes from the first session
        again. The other one's app stays open."""
        self.app = None

    def its_session_dies(self):
        """That session's app is killed, as when it crashes or its window is
        closed. What the main agent does next comes from a new session."""
        self.app.kill()
        self.app.wait()
        self.app = None

    def _script(self, path, text):
        path.write_text(text)
        path.chmod(0o755)

    def write(self, path, text):
        (self.checkout / path).parent.mkdir(parents=True, exist_ok=True)
        (self.checkout / path).write_text(text)

    def takes_away(self, path):
        (self.checkout / path).unlink()

    def holds(self, path):
        file = self.checkout / path
        return file.read_text() if file.exists() else None

    def git(self, *arguments):
        return subprocess.run(["git", "-C", str(self.checkout), *arguments], check=True, capture_output=True,
                              text=True).stdout

    def suite_is_loud(self, runner):
        """The shop's suite says what failed as that runner does, minitest in
        its output or junit in a report, and then 400 lines about the rest."""
        self._script(self.checkout / "suite", self._loud_suite(runner))
        self.git("commit", "-q", "-a", "-m", "loud")
        self.first = self.head()

    def suite_names_the_file_of_each_test(self, as_):
        """The report gives every test that file, as minitest's does with the
        first of a group, or none at all, as many runners do."""
        suite = (self.checkout / "suite").read_text()
        given = f" file={{quoteattr({as_!r})}}" if as_ else ""
        self._script(self.checkout / "suite", suite.replace(" file={quoteattr(str(c))}", given))
        self.git("commit", "-q", "-a", "-m", "reports files its own way")
        self.first = self.head()

    def suite_is_loud_by_test(self, path, names, numbered=False):
        """That check holds several tests, and the report has a case for each.
        Numbered, it puts a number before each name, as minitest's does, so
        taking a test out gives those after it other numbers."""
        self._script(self.checkout / "suite", self._loud_suite(by_test={path: names}, numbered=numbered))
        self.git("commit", "-q", "-a", "-m", "loud by test")
        self.first = self.head()

    def _loud_suite(self, runner="junit", leaves_out="", skips="", by_test=(), numbered=False):
        return LOUD_SUITE.replace("BY_TEST", repr(dict(by_test))).replace("NUMBERS", "numbered" if numbered else "").replace("RUNNER", runner).replace("LEFT_OUT", leaves_out).replace("SKIPPED", skips)

    def suite_is_changed(self, leaves_out="", skips=""):
        """The main agent changes what the suite runs: it leaves that check
        out, or skips it and says so in its report."""
        self._script(self.checkout / "suite", self._loud_suite(leaves_out=leaves_out, skips=skips))

    def builder_will_change_the_suite(self, leaves_out):
        self._script(self.room / "another suite", self._loud_suite(leaves_out=leaves_out))
        self._will("builder", 'cp "$ROOM/another suite" suite')

    def suite_stops_reporting(self):
        """The next runs write no report, and leave the last one there."""
        (self.room / "no report").touch()

    def suite_fails_whatever_is_there(self):
        """The suite fails from now on for a reason outside the checkout, as
        when a database it needs is down."""
        (self.room / "database is down").touch()

    def linter_wants(self, allowed):
        """The shop's own lint command, which finds its files itself. It
        corrects tabs, and refuses any line longer than that."""
        self._script(self.room / "lint", f"""#!/usr/bin/env python3
import os, pathlib, sys
cut_off = pathlib.Path({str(self.room / "cut off")!r})
if cut_off.exists():
    cut_off.unlink()
    os.killpg(os.getpgrp(), 9)
open({str(self.room / "order")!r}, "a").write("lint\\n")
bad = len(sys.argv) > 1
for file in sorted([*pathlib.Path("checks").glob("*.sh"), *pathlib.Path("engine").glob("*.txt")]):
    text = file.read_text()
    if "\\t" in text:
        text = text.replace("\\t", "  ")
        file.write_text(text)
    for line in text.splitlines():
        if len(line) > {allowed}:
            bad = True
            print(str(file) + ": line too long")
sys.exit(bad)
""")
        return str(self.room / "lint")

    def order(self):
        """Each time the linter or the suite ran, in order."""
        return (self.room / "order").read_text().split()

    def suite_runs(self):
        return self.order().count("suite")

    def refuse_commits(self, saying):
        self._script(self.checkout / ".git" / "hooks" / "commit-msg", f"#!/bin/sh\necho '{saying}' >&2\nexit 1\n")

    def allow_commits(self):
        (self.checkout / ".git" / "hooks" / "commit-msg").unlink()

    def next_commit_cuts_the_cycle_off(self):
        """The cycle is killed, with git, just after git takes its next
        commit and before the cycle can remember it. Once only."""
        self._cut_off_at("post-commit")

    def next_rebase_cuts_the_cycle_off(self):
        """The cycle is killed, with git, just after git has rebased the
        story's commits and before the cycle can check them. Once only."""
        self._cut_off_at("post-rewrite")

    def next_lint_cuts_the_cycle_off(self):
        """The cycle is killed as it next runs the shop's linter, which it
        does once a specialist has finished its run. Once only."""
        (self.room / "cut off").touch()

    def _cut_off_at(self, hook):
        self._script(self.checkout / ".git" / "hooks" / hook, '#!/bin/sh\nrm "$0"\nkill -9 0\n')

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    # What each specialist does on its next turn.

    def _will(self, capability, does):
        self.turns += 1
        (self.room / "turns" / f"{capability}-{self.turns:03}").write_text(does)

    def tester_will(self, does):
        self._will("tester", does)

    def tester_will_write(self, path, text):
        self._will("tester", f"cat > {path} <<'TEXT'\n{text.removesuffix(chr(10))}\nTEXT")

    def tester_will_test_for(self, word):
        self.tester_will_write(f"checks/{word}.sh",
                               f"grep -q {word} engine/pay.txt || {{ echo 'the till refused {word}'; exit 1; }}")

    def reply_is_cut_short(self, capability, after="true"):
        """That specialist's provider cuts its next reply short, once it has
        done this much, so its run ends early with nothing handed in."""
        self._will(capability, f"is cut short\n{after}")

    def run_stops(self, capability, saying, exit_status=1):
        """That specialist's next run ends without finishing, and its own
        answer says this of why. The launcher says the run failed, unless
        another exit status is given."""
        self._will(capability, "is cut short " + json.dumps({"saying": saying, "exit": exit_status}) + "\ntrue")

    def tester_will_break_its_job(self):
        self._will("tester", "breaks its job")

    def agent_adds(self, word):
        with (self.checkout / "engine/pay.txt").open("a") as pay:
            print(f"takes {word}", file=pay)

    def builder_will_add(self, word):
        self._will("builder", f"echo 'takes {word}' >> engine/pay.txt")

    def main_agent_is(self, name):
        """The agent that runs the cycle, as its settings name it."""
        self.surroundings["MAINLINE_AGENT"] = name

    def in_codex(self):
        """The main agent is Codex, which says so to each command it runs."""
        self.surroundings["CODEX_THREAD_ID"] = "thread-1"

    def in_antigravity(self):
        """The main agent is Antigravity, which marks each command it runs."""
        self.surroundings["ANTIGRAVITY_AGENT"] = "1"

    # What the main agent runs.

    def around(self):
        """What the cycle and its hook run with: the stand-in for curl comes
        first, so neither reaches the real Mainline."""
        return {**self.surroundings, "ROOM": str(self.room), "PATH": f"{self.room / 'bin'}:{self.surroundings.get('PATH', '')}"}

    def _run(self, *arguments, inside="."):
        words = [sys.executable, str(self.room / "bin" / "mainline-cycle"), *arguments]
        if self.app:
            print(json.dumps({"words": words, "cwd": str(self.checkout / inside), "env": self.around()}), file=self.app.stdin,
                  flush=True)
            self.code, self.output = json.loads(self.app.stdout.readline())
            return self.code
        # In a group of its own, so a test can cut the cycle off with all it started.
        ran = subprocess.run(words, check=False, cwd=self.checkout / inside, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, env=self.around(), start_new_session=True)
        self.code, self.output = ran.returncode, ran.stdout + ran.stderr
        return self.code

    def start(self, story="ABC12345", suite="./suite", lint=None, migrations=(), reports=False):
        """Begins the story, from the tester's job on its first scenario. The
        reports are the files the suite writes, or only the folder they go in."""
        more = [] if lint is None else ["--lint", lint]
        where = {"files": self.room / "reports" / "*.xml", "folder": self.room / "reports"}
        more += ["--reports", str(where["files" if reports is True else reports])] if reports else []
        for path in migrations:
            more += ["--migrations", path]
        return self._run("start", self._scenario_job("tester", "Pay by card", story), "--suite", suite, *more)

    def _job(self, capability, short_id, **parts):
        path = self.room / f"{capability}-job.json"
        where = "https://elsewhere.example" if self.elsewhere else self.mainline
        record = {"url": f"{where}/api/runs", "token": self.job_pass}
        cycle = {"cycle": {"version": self.cycle_needed, "steps": [{"kind": kind} for kind in self.play],
                           **({} if self.mends is None else {"mends": self.mends})}} \
            if self.play or self.cycle_needed != 1 or self.mends is not None else {}
        # Mainline makes a job for one run, so no two are the same.
        self.jobs += 1
        path.write_text(json.dumps({"capability": capability, "image": "mainline/specialist:0.3.1", "made": self.jobs,
                                    "story": {"id": "1", "short_id": short_id, "title": "Checkout"}, "record": record,
                                    **cycle, **parts}))
        return str(path)

    def jobs_now_carry(self, job_pass):
        """Each job Mainline makes from now on carries this pass, as a job
        made later than another carries a newer one."""
        self.job_pass = job_pass

    def jobs_now_come_from_mainlines_other_address(self):
        """Each job from now on names the Mainline teams try things out on,
        as a job made there for a story of the same name would."""
        self.mainline = "https://dev.mainline.dev"

    def pass_last_sent(self):
        """The pass the cycle last sent Mainline, apart from telling it a step."""
        headers = self.room / "curl.headers"
        sent = re.findall(r"^Authorization: Bearer (\S+)$", headers.read_text(), re.MULTILINE) if headers.exists() else []
        return sent[-1] if sent else None

    def team_lets_the_cycle_try(self, times):
        """The team sets in Mainline how many times the cycle may try to mend
        a fault, so Mainline says so when the cycle asks, and each job from
        now on says so too."""
        self.mends = times
        (self.room / "team-mends").write_text(json.dumps({"mends": times}))

    def job_says_the_cycle_may_try(self, times):
        """Each job handed to the cycle from now on says the cycle may try
        this many times, whatever the team set in Mainline."""
        self.mends = times

    def mends_were_asked_with(self):
        """The pass the cycle last asked Mainline with how many times it may
        try, and whether it was on a command line."""
        def read(name):
            return (self.room / name).read_text() if (self.room / name).exists() else ""

        sent = re.findall(r"^Authorization: Bearer (\S+)$", read("asked-mends.headers"), re.MULTILINE)
        return {"pass": sent[-1] if sent else None, "on_command_line": "pass-for-one-run" in read("asked-mends.log")}

    def play_has(self, *kinds):
        """The story's play has these steps, in this order, and each job
        from Mainline says so."""
        self.play = kinds

    def play_needs_a_newer_plugin(self):
        """The story's play has steps a newer plugin's cycle follows, and each
        job from Mainline says so."""
        self.cycle_needed = 99

    def play_version_is_written(self, version):
        """Each job from Mainline gives the version of the play's steps
        written this way, such as the text "2" where a number belongs."""
        self.cycle_needed = version

    # A play where nobody else writes the tests: the main agent does.

    def starts_on_the_default_play(self, migrations=(), lint=None):
        """Begins the story on a play with no tester, from the main agent's
        own job on its first scenario."""
        more = [] if lint is None else ["--lint", lint]
        for path in migrations:
            more += ["--migrations", path]
        self.mainline_will_answer(200, step="suite", work="wait")
        return self._run("start", self.own_job(), "--suite", "./suite", "--reports", str(self.room / "reports" / "*.xml"),
                         *more)

    def own_job(self, scenario="Pay by card", pass_for="coordinator", of_story=OWN_STORY, story="ABC12345", **parts):
        """The main agent's own job. Its pass says whose it is and of which
        story, as Mainline signed it, whatever the file around it says."""
        says = base64.urlsafe_b64encode(json.dumps({"capability": pass_for, "story": of_story}).encode()).decode()
        return self._job("coordinator", story, scenario={"name": scenario, "text": f"Scenario: {scenario}"},
                         story={"id": OWN_STORY, "short_id": story, "title": "Checkout"}, tests=["checks"], test_drivers=["checks/wiring"],
                         record={"url": f"{self.mainline}/api/runs", "token": f"{says}:1.signed"}, **parts)

    def tries_the_default_play_with(self, job):
        return self._run("start", job, "--suite", "./suite", "--reports", str(self.room / "reports" / "*.xml"))

    def writes_a_test_for(self, word):
        """The main agent writes the scenario's test itself."""
        self.write(f"checks/{word}.sh", f"grep -q {word} engine/pay.txt\n")

    def sees_its_test_fail(self, scenario="Pay by card"):
        return self._run("red", self.own_job(scenario))

    def developer_has_let_a_story_start(self, migrations=(), lint=None):
        """A story was started in this checkout before with these, and the
        developer was asked."""
        assert self.start(migrations=migrations, lint=lint) == 0, self.output
        self.cycle_is_gone()

    def cycle_is_gone(self):
        """The story's cycle has ended here, and what the developer agreed to
        in this checkout is still kept."""
        assert self.stop() == 0, self.output

    def developer_commits(self, path, text):
        self.write(path, text)
        self.git("add", path)
        self.git("commit", "-q", "-m", f"add {path}")

    def gits_folder_is_elsewhere(self):
        """The checkout's own git folder lives outside it, as a submodule's
        does. Returns where."""
        elsewhere = self.room / "kept-elsewhere"
        self.git("init", "-q", f"--separate-git-dir={elsewhere}")
        return elsewhere

    def mends_mainline_was_told(self):
        """Each fault the cycle told a Mainline that answered it had mended,
        in order: its kind, what went wrong and what the cycle did."""
        bodies = self.room / "mended.bodies"
        return [json.loads(line) for line in bodies.read_text().splitlines() if line.strip()] if bodies.exists() else []

    def mends_were_sent_with(self):
        """The pass the cycle last told Mainline of a mend with, whether it
        was on a command line, and where it was sent."""
        def read(name):
            return (self.room / name).read_text() if (self.room / name).exists() else ""

        sent = re.findall(r"^Authorization: Bearer (\S+)$", read("mended.headers"), re.MULTILINE)
        return {"pass": sent[-1] if sent else None, "on_command_line": "pass-for-one-run" in read("mended.log"),
                "to": read("mended.url").strip() or None}

    def commands_mainline_was_told_were_left(self):
        """How many commands Mainline was last told were left to the app, or
        None when it was told of none."""
        body = self.room / "left.body"
        return json.loads(body.read_text())["commands"] if body.exists() else None

    def _scenario_job(self, capability, scenario, story):
        return self._job(capability, story, scenario={"name": scenario, "text": f"Scenario: {scenario}"},
                         **({"may_edit": ["checks"], "may_not_read": ["checks/wiring"]} if capability == "tester" else
                            {"may_edit": ["engine", "migrate", "checks/wiring"], "may_not_read": [".git"]}))

    def job_naming_the_suite(self, command, report, **more):
        """The tester's job, with the suite the repo's setup in Mainline names,
        and whether the developer says yes to it first, as confirm_first.
        Mainline says the same when it is asked."""
        if not more.get("confirm_first"):
            self.mainline_will_answer(200, step="suite", work="go_on")
        return self._job("tester", "ABC12345", scenario={"name": "Pay by card", "text": "Scenario: Pay by card"},
                         may_edit=["checks"], may_not_read=["checks/wiring"],
                         suite={"command": command, "report": report, **more})

    def has_a_remote(self):
        """The checkout came from a remote, and trunk is pushed to it."""
        remote = self.room / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True, capture_output=True)
        self.git("remote", "add", "origin", str(remote))
        self.git("push", "-q", "-u", "origin", "master")

    def loses_its_remote(self):
        """The checkout's remote is taken away, as git remote remove does."""
        self.git("remote", "remove", "origin")

    def pushes(self):
        ran = subprocess.run(["git", "-C", str(self.checkout), "push", "-q"], check=False, capture_output=True,
                             text=True, env={**os.environ, "ROOM": str(self.room)})
        assert ran.returncode == 0, ran.stderr

    def red(self, scenario="Pay by card", story="ABC12345", inside=".", job_for="tester"):
        return self._run("red", self._scenario_job(job_for, scenario, story), inside=inside)

    def red_with_the_same_job(self):
        """The main agent runs the tester again on the very job it just ran,
        as an agent does that never saw its step finish."""
        return self._run("red", str(self.room / "tester-job.json"))

    def sends_the_test_back(self, scenario="Pay by card"):
        """The main agent says the tester's test fails for the wrong reason."""
        return self._run("red", self._scenario_job("tester", scenario, "ABC12345"), "--broken")

    def update(self, name="cash", file="checks/cash.sh", scenario="Pay by card", job_for="tester"):
        """The tester's job to bring one older test in line."""
        named = {"old_test": {"file": file, "name": name}} if name else {}
        job = self._job(job_for, "ABC12345", scenario={"name": scenario, "text": f"Scenario: {scenario}"},
                        may_edit=[file], may_not_read=["checks/wiring"], **named)
        return self._run("update", job)

    def green(self, scenario="Pay by card", story="ABC12345", job_for="builder", says=None):
        more = [] if says is None else ["--say", says]
        return self._run("green", self._scenario_job(job_for, scenario, story), *more)

    def help_for(self, step):
        code, output = self.code, self.output
        try:
            self._run(step, "--help")
            assert self.code == 0, self.output
            return self.output
        finally:
            self.code, self.output = code, output

    def built(self):
        """The main agent says it has built the scenario itself."""
        return self._run("green")

    def scenario_is_committed(self, word="cards"):
        self.scenario_is_red(word, f"Pay by {word}")
        self.agent_adds(word)
        assert self.built() == 0, self.output
        assert self.commit(f"take {word}") == 0, self.output

    def files_in(self, commit):
        return self.git("show", "--format=", "--name-only", commit).split()

    def holds_at(self, commit, path):
        return self.git("show", f"{commit}:{path}")

    def commits_made(self):
        """Each commit since the first, oldest first, by its hash."""
        return self.git("rev-list", "--reverse", f"{self.first}..HEAD").split()

    def all_commits(self):
        """The hash of each commit since the start."""
        return self.git("rev-list", "--reverse", f"{self.first}..HEAD").split()

    def run_calls_itself(self, capability, name):
        """That specialist's runs answer under this name, whatever their job
        is."""
        (self.room / f"{capability}.json").write_text(json.dumps({"capability": name}))

    def reviewer_will_leave(self, *heads_ups):
        (self.room / "reviewer.json").write_text(json.dumps({"heads_ups": [
            {"heads_up": each, "reason": "It matters.", "source": {"kind": "code", "path": "engine/pay.txt", "line": 1}}
            for each in heads_ups]}))

    def refactorer_will_suggest(self, *names):
        (self.room / "refactorer.json").write_text(json.dumps({"refactorings": [
            {"refactoring": name, "what": f"{name} in the till.", "reason": "Easier to read.",
             "path": "engine/pay.txt", "line": 1} for name in names]}))

    def refactorer_will(self, does, done=True):
        (self.room / "refactorer.json").write_text(json.dumps({"done": done}))
        self._will("refactorer", does)

    def review(self, commits=None):
        return self._run("review", self._job("reviewer", "ABC12345", commits=commits or self.all_commits()))

    def suggest(self, commits=None, refactorings=None):
        """The refactorer suggests, on a job that says what the team chose
        for its refactorings: ask_me, make_them_all, or with None nothing, as
        a job made before Mainline asked."""
        told = {"refactorings": {"choice": refactorings, "ask_first": refactorings == "ask_me"}} if refactorings else {}
        return self._run("suggest", self._job("refactorer", "ABC12345", step="suggest",
                                              commits=commits or self.all_commits(), **told))

    def tidy(self, number, step="do"):
        return self._run("tidy", self._job("refactorer", "ABC12345", step=step), str(number))

    def tidies(self, number):
        """The main agent starts a refactoring the developer picked, to make
        it itself, with no refactorer's job."""
        return self._run("tidy", str(number))

    def security_will_find(self, *problems):
        (self.room / "security.json").write_text(json.dumps({"heads_ups": [
            {"heads_up": each, "reason": "It is not theirs.", "scenario": "Pay by card",
             "source": {"kind": "code", "path": "engine/pay.txt", "line": 1}} for each in problems]}))

    def secure(self, commits=None):
        """The security specialist reads the story's change."""
        return self._run("secure", self._job("security", "ABC12345", commits=commits or self.all_commits()))

    def fixes(self, number):
        """The main agent starts to fix a problem that was found."""
        return self._run("fix", str(number))

    def ships_unfixed(self, number):
        """The developer chooses to ship a problem that was found."""
        return self._run("unfixed", str(number))

    def heads_ups_to_record(self):
        """What the last step gave the main agent to record in Mainline, by
        what each says. Each says it was fixed."""
        given = [json.loads(line) for line in self.output.splitlines() if line.startswith('{"heads_up"')]
        assert all(each["fixed"] is True and each["scenario"] == "Pay by card" for each in given), given
        return [each["heads_up"] for each in given]

    def pushes_to_trunk(self):
        """Whether git lets the main agent push the story's commits."""
        ran = subprocess.run(["git", "-C", str(self.checkout), "push", "-q", "origin", "HEAD:master"], check=False,
                             capture_output=True, text=True, env=self.surroundings)
        self.output = ran.stdout + ran.stderr
        return ran.returncode == 0

    def machine_name_is_set_to(self, setting):
        """The developer sets what the plugin calls their machine, or with
        None leaves it as it comes, not set."""
        self.surroundings.pop(MACHINE_NAME, None)
        if setting is not None:
            self.surroundings[MACHINE_NAME] = setting

    def main_agent_tries(self, tool, inside=".", hook=None, session="one", **wants):
        """What the plugin's hook says when the main agent asks to use a tool:
        allow, deny, ask, or None to leave it to Claude Code. The hook is the
        command a plugin's hooks run, Claude Code's by default. The call comes
        from the agent's session, unless session is None. What the hook sends
        on in the tool's place is kept as sent_on."""
        asked = json.dumps({"hook_event_name": "PreToolUse", "cwd": str(self.checkout / inside), "tool_name": tool,
                            "tool_input": wants, "transcript_path": "/sessions/one.jsonl",
                            **({"session_id": session} if session else {})})
        hook = hook or [sys.executable, str(self.room / "bin" / "mainline-cycle"), "hook"]
        ran = subprocess.run(hook, input=asked, cwd=self.checkout / inside, capture_output=True, text=True,
                             check=True, env=self.around())
        said = json.loads(ran.stdout)["hookSpecificOutput"] if ran.stdout.strip() else {}
        self.output = said.get("permissionDecisionReason", "")
        self.sent_on = said.get("updatedInput")
        return said.get("permissionDecision")

    def reads(self, path):
        return self.main_agent_tries("Read", file_path=str(self.checkout / path))

    def says_it_is_ready_for_its_walkthrough(self):
        return self.main_agent_tries("mcp__plugin_mainline_mainline__ready_for_walkthrough", story_id="1")

    def calls(self, story="ABC12345"):
        """Each tool call the main agent made while that story was worked."""
        log = self.checkout / ".git" / "mainline-cycle" / f"calls-{story}.jsonl"
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    def edits(self, path):
        return self.main_agent_tries("Edit", file_path=str(self.checkout / path), old_string="a", new_string="b")

    def runs_in_the_shell(self, command, inside="."):
        return self.main_agent_tries("Bash", inside=inside, command=command)

    def codex_tries(self, tool, inside=".", **wants):
        """What the hook in the Codex plugin says when Codex asks to use a
        tool: deny, or None to leave it to Codex and its rules."""
        hooks = json.loads(CODEX_HOOKS.read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        return self.main_agent_tries(tool, inside=inside, hook=["sh", "-c", hooks.replace(
            "${PLUGIN_ROOT}/scripts/mainline-cycle", str(self.room / "bin" / "mainline-cycle"))], **wants)

    def codex_patches(self, *changes, inside="."):
        """Codex changes files with one patch: each change is the file and
        what happens to it, added, updated, deleted, or moved to a path."""
        lines = ["*** Begin Patch"]
        for path, how in changes:
            if how.startswith("moved to "):
                lines += [f"*** Update File: {path}", f"*** Move to: {how[len('moved to '):]}", "@@", "-a", "+b"]
            else:
                lines += [f"*** {CODEX_SAYS[how]} File: {path}", *({"added": ["+b"], "updated": ["@@", "-a", "+b"],
                                                                      "deleted": []}[how])]
        return self.codex_tries("apply_patch", inside=inside, command="\n".join([*lines, "*** End Patch"]))

    def codex_edits(self, path):
        return self.codex_patches((path, "updated"))

    def codex_runs_in_the_shell(self, command, inside="."):
        return self.codex_tries("Bash", inside=inside, command=command)

    def codex_asks_before(self, command):
        """Whether the rules the cycle gave Codex have it ask the developer
        before it runs that command, and None when no rule names it. Codex
        sees a command's words only when it is one plain command whose
        program isn't quoted, and knows a program by its name alone."""
        rules = self.room / "codex" / "rules" / "mainline.rules"
        if command.lstrip()[:1] in "'\"" or re.search(r"[;&|<>`$()]", command):
            return False
        words = shlex.split(command)
        words[0] = os.path.basename(words[0])
        decided = set()
        for pattern, decision in re.findall(r"prefix_rule\(\s*pattern\s*=\s*(\[.*?\]\]?)\s*,\s*decision\s*=\s*\"(\w+)\"",
                                            rules.read_text() if rules.exists() else "", re.DOTALL):
            pattern = ast.literal_eval(pattern)
            if len(words) >= len(pattern) and all(
                    word in each if isinstance(each, list) else word == each for word, each in zip(words, pattern)):
                decided.add(decision)
        return None if not decided else "forbidden" in decided or "prompt" in decided

    def app_asks_before(self, command, codex=False):
        """Whether that app stops for the developer before its agent runs the
        command, and the command as the agent ran it in the end: Codex's hook
        can say to run it another way."""
        if not codex:
            return self.runs_in_the_shell(command) == "ask", command
        if self.codex_runs_in_the_shell(command) == "deny":
            command = self.output.splitlines()[-1].strip()
            assert self.codex_runs_in_the_shell(command) is None, self.output
        return self.codex_asks_before(command) is not False, command

    def runs_the_command(self, command):
        """The main agent runs one of the cycle's commands, as it is typed."""
        return self._run(*shlex.split(command)[1:])

    def codex_rules(self):
        rules = self.room / "codex" / "rules" / "mainline.rules"
        return rules.read_text() if rules.exists() else None

    def cycle(self):
        """The cycle's own path, as the main agent runs it."""
        return str(self.room / "bin" / "mainline-cycle")

    def agree(self):
        """The developer agrees to the migration they were shown."""
        return self._run("agree")

    def mainline_will_answer(self, status, **said):
        """Mainline's answer to what the cycle sends it, which a stand-in for
        curl notes: its command line, the address, the headers and the body."""
        self._script(self.room / "bin" / "curl", CURL.replace("STATUS", str(status)).replace("SAID", json.dumps(said)))

    def mainline_is_busy_once(self):
        """Mainline has too much to do for the next step the cycle tells it,
        and takes each one after that."""
        taken = f'"$([ "$(wc -l < "$notes.log")" -gt {self.times_mainline_was_told() + 1} ] && echo 200 || echo 429)"'
        self.mainline_will_answer(taken)

    def mainline_is_not_there(self):
        self._script(self.room / "bin" / "curl", f"#!/bin/sh\n{NOTES}exit 7\n")

    def job_records_elsewhere(self):
        """The next tester's job names an address that isn't Mainline's."""
        self.elsewhere = True

    def sent_to_mainline(self):
        """Where the cycle sent something, with what, and whether the pass was
        on a command line."""
        def read(name):
            return (self.room / name).read_text() if (self.room / name).exists() else None

        log = read("curl.log") or ""
        return {"url": (read("curl.url") or "").strip() or None, "headers": read("curl.headers") or "",
                "body": json.loads(read("curl.body")) if read("curl.body") else None,
                "pass_on_command_line": "pass-for-one-run" in log, "sent": bool(log)}

    def says_wrong(self, which):
        """The developer's answer to a conflict: which of the older test, the
        scenario and the build is wrong."""
        return self._run("wrong", which)

    def says_already_built(self):
        """The developer's answer to a tester's test that already passes: an
        earlier scenario's work built this one."""
        return self._run("built")

    def retest(self, scenario="Pay by card"):
        """The developer's answer to a tester's test that already passes: it
        doesn't test the scenario, so the tester runs again."""
        return self._run("retest", self._scenario_job("tester", scenario, "ABC12345"))

    def drop(self):
        """The developer throws the scenario's work away."""
        return self._run("drop")

    def stop(self):
        """The developer ends the cycle, and keeps the checkout as it is."""
        return self._run("stop")

    def gives_up(self):
        """The developer has the main agent give the story up."""
        return self._run("abandon")

    def told_mainline_it_was_given_up(self):
        """What Mainline was last told of a story given up: the step it was
        on and each kind of thing left, or None when it was told of nothing
        of the sort."""
        sent = self.sent_to_mainline()
        if not (sent["url"] or "").endswith("/api/given-up"):
            return None
        return {"step": sent["body"]["step"], "left": [each["kind"] for each in sent["body"]["left"]]}

    def step_mainline_was_told(self):
        """The step of the cycle's Mainline was last told of, with its
        scenario, or None when it was told of none."""
        told = self.room / "steps.body"
        return json.loads(told.read_text()) if told.exists() else None

    def times_mainline_was_told(self):
        """How many times the cycle has told Mainline a step."""
        log = self.room / "steps.log"
        return len(log.read_text().splitlines()) if log.exists() else 0

    def told_to_update(self):
        """Whether the cycle last said the play needs a newer version of the
        steps than its plugin follows."""
        told = re.search(r"^Steps here: version (\d+)\. The play needs: version (\d+)\.$", self.output, re.MULTILINE)
        return bool(told) and int(told.group(2)) > int(told.group(1))

    def said_mainline_has_it(self):
        """Whether the cycle last said Mainline took what it was told."""
        return bool(re.search(r"^Mainline has it\b", self.output, re.MULTILINE))

    def where(self, with_a_new_job=False):
        """The main agent asks where the cycle is, handing it a job Mainline
        just made for the story when it has a new one."""
        return self._run("status", *([self._scenario_job("tester", "Pay by card", "ABC12345")] if with_a_new_job else []))

    def commit(self, message="pay by card"):
        return self._run("commit", "--message", message)

    def rebase(self):
        """The main agent rebases the story's commits onto trunk."""
        return self._run("rebase")

    def push(self):
        """The main agent has the cycle push the story's commits to trunk."""
        return self._run("push")

    def push_agreed(self):
        """The main agent has the cycle push once the developer said yes."""
        return self._run("push-agreed")

    def keeps(self, side):
        """The main agent has the cycle keep trunk's version or the story's,
        once the developer picked it."""
        return self._run("keep", side)

    def picks(self, answer):
        """The developer picks that answer to the cycle's last question, and
        the main agent runs the step that follows it."""
        then = next((each["then"] for asked in self.asked() for each in asked["answers"] if each["answer"] == answer), None)
        assert then, f"The cycle offered no answer that says {answer}: {self.output}"
        return self._run(*re.search(r"mainline-cycle ([a-z ]+)", then).group(1).split())

    def others_can_read_what_the_cycle_remembers(self):
        """Each file the cycle keeps of the story, the run pass among them,
        that somebody else on the machine could read."""
        kept = pathlib.Path(self.git("rev-parse", "--absolute-git-dir").strip()) / "mainline-cycle"
        return sorted(file.name for file in kept.glob("story.json*") if file.stat().st_mode & 0o077)

    def set_aside(self, path):
        """What that file held each time the cycle set the checkout aside
        before going back to an earlier commit."""
        kept = self.git("for-each-ref", "--format=%(refname)", "refs/mainline-cycle/set-aside").split()
        return [self.git("show", f"{ref}:{path}") for ref in kept]

    # Trunk, on a remote others push to.

    def follows_a_trunk(self):
        """The shop's master follows master on a remote."""
        trunk = self.room / "trunk.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "master", str(trunk)], check=True)
        self.git("remote", "add", "origin", str(trunk))
        self.git("push", "-q", "-u", "origin", "master")

    def commits_not_on_trunk(self):
        """Each commit here that trunk hasn't got, oldest first: its hash,
        and the first line of its message."""
        return dict(line.split(" ", 1) for line in
                    self.git("log", "--reverse", "--format=%H %s", "@{upstream}..HEAD").splitlines())

    def trunks_suite_needs_mainline_told(self, words):
        """Someone else pushes a check to trunk that passes only once the
        cycle has told Mainline of a mend in these words."""
        self.trunk_moves("checks/told.sh", f'grep -q "{words}" "$ROOM/mended.bodies"\n')

    def trunk_is_at(self):
        """The commit trunk is at on the remote."""
        return self.git("ls-remote", "origin", "refs/heads/master").split()[0]

    def trunk_is(self, state, broken_by=None, **more):
        """What Mainline says of trunk from now on, with the commit that broke
        it when it is red, and anything more it says with that."""
        self.mainline_will_answer(200, trunk=state, **({"broken_by": [broken_by]} if broken_by else {}), **more)

    def team_asks_before_each_push(self):
        """The team has its agents ask their person before each push."""
        self.trunk_is("green", ask_first=True)

    def trunk_will_turn_red_while_the_suite_runs(self):
        """What Mainline says of trunk changes to red, while the loud suite
        next runs."""
        was = (self.room / "bin" / "curl").read_text()
        self.trunk_is("red", broken_by="0" * 40)
        later = self.room / "curl once red"
        shutil.move(self.room / "bin" / "curl", later)
        self._script(self.room / "bin" / "curl", was)
        (self.room / "while the suite runs").write_text(f"mv {shlex.quote(str(later))} {shlex.quote(str(self.room / 'bin' / 'curl'))}\n")

    def trunk_takes_away(self, path):
        """Someone else pushes a commit to trunk that deletes that file."""
        self.trunk_moves(path, None)

    def trunk_moves(self, path, text, saying=None):
        """Someone else pushes a commit to trunk that writes that file, or
        deletes it when given nothing to write, with that message."""
        other = self.room / "other"
        if not other.exists():
            subprocess.run(["git", "clone", "-q", str(self.room / "trunk.git"), str(other)], check=True)
        mate = ["git", "-C", str(other), "-c", "user.email=mate@example.com", "-c", "user.name=Mate"]
        subprocess.run([*mate, "pull", "-q"], check=True)
        (other / path).parent.mkdir(parents=True, exist_ok=True)
        if text is None:
            (other / path).unlink()
        else:
            (other / path).write_text(text)
        subprocess.run([*mate, "add", "-A"], check=True)
        subprocess.run([*mate, "commit", "-q", "-m", saying or f"trunk writes {path}"], check=True)
        subprocess.run([*mate, "push", "-q"], check=True)

    def trunk_will_move_while_the_suite_runs(self, path, text):
        """Someone else pushes a commit to trunk that writes that file, once,
        while the loud suite next runs."""
        other = self.room / "other"
        mate = f"git -C {shlex.quote(str(other))} -c user.email=mate@example.com -c user.name=Mate"
        (self.room / "while the suite runs").write_text(
            f"set -e\n{mate} pull -q\necho {shlex.quote(text)} > {shlex.quote(str(other / path))}\n{mate} add -A\n"
            f"{mate} commit -q -m {shlex.quote(f'trunk writes {path}')}\n{mate} push -q\n")

    def while_the_suite_runs(self, command):
        """The loud suite, as it next runs, runs this in the checkout too."""
        (self.room / "while the suite runs").write_text(f"cd {shlex.quote(str(self.checkout))} && {command}\n")

    def story_was_begun_by_an_older_plugin(self):
        """The cycle remembers the story as version 0.5.9 began it, which
        kept no word on where the branch was then."""
        kept, = (self.checkout / ".git").rglob("story.json")
        known = json.loads(kept.read_text())
        known.pop("began_at", None)
        kept.write_text(json.dumps(known))

    def trunks_commits(self):
        """The first line of each commit trunk has on the remote, oldest first."""
        return subprocess.run(["git", "-C", str(self.room / "trunk.git"), "log", "--reverse", "--format=%s", "master"],
                              check=True, capture_output=True, text=True).stdout.splitlines()

    def suite_last_passed_on(self):
        """The commit the checkout was at when the loud suite last passed."""
        return (self.room / "suite passed on").read_text().strip()

    # What a person, or the main agent, does with git itself.

    def rebases_by_hand(self):
        """Puts the shop's commits onto trunk as it is now with git itself,
        so the cycle isn't the one that rebased them."""
        self.git("pull", "-q", "--rebase")

    def _commit_made_here_under_the_shops(self, path, text):
        """Makes a commit with git itself that writes that file, on what the
        shop's commits stand on, and goes back to the shop's branch. The
        commit: no remote has it."""
        quiet = ("-c", "core.hooksPath=/dev/null")
        self.git(*quiet, "checkout", "-q", "--detach", self.git("merge-base", "HEAD", "@{upstream}").strip())
        self.write(path, text)
        self.git("add", "--", path)
        self.git(*quiet, "commit", "-q", "-m", f"slip in {path}")
        made = self.git("rev-parse", "HEAD").strip()
        self.git(*quiet, "checkout", "-q", "master")
        return made

    def rebases_onto_a_branch_made_here(self, path, text):
        """Somebody makes a branch here holding a commit of their own, has
        the shop's branch follow it as its trunk, and puts the shop's commits
        onto it with git itself."""
        self.git("branch", "-q", "invented", self._commit_made_here_under_the_shops(path, text))
        self.git("branch", "-q", "--set-upstream-to=invented")
        self.git("rebase", "-q", "invented")

    def rebases_onto_a_trunk_moved_here(self, path, text):
        """Somebody moves what git keeps here of the remote's trunk to a
        commit of their own, which the remote hasn't got, and puts the shop's
        commits onto it with git itself."""
        self.git("update-ref", "refs/remotes/origin/master", self._commit_made_here_under_the_shops(path, text))
        self.git("rebase", "-q", "origin/master")

    def trunk_refuses_pushes(self, saying):
        """The remote turns every push to trunk away, and says why."""
        self._script(self.room / "trunk.git" / "hooks" / "pre-receive", f"#!/bin/sh\necho {shlex.quote(saying)} >&2\nexit 1\n")

    def remote_is_out_of_reach(self):
        """The remote the shop's branch follows stops answering."""
        (self.room / "trunk.git").rename(self.room / "trunk-out-of-reach.git")

    def commits_by_hand(self, message, files, trailer=None):
        """Writes the files, stages only them and commits, with the repo's
        hooks. Whether git took the commit."""
        for path, text in files.items():
            self.write(path, text)
        self.git("add", "--", *files)
        more = [] if trailer is None else ["-m", trailer]
        ran = subprocess.run(["git", "-C", str(self.checkout), "commit", "-q", "-m", message, *more], check=False,
                             capture_output=True, text=True, env={**os.environ, "ROOM": str(self.room)})
        self.code, self.output = ran.returncode, ran.stdout + ran.stderr
        return self.code

    def tester_run(self):
        """The run the tester's last test came from, as the cycle named it."""
        named = re.findall(r"^Tester's run: (\S+)$", self.output, re.MULTILINE)
        return named[-1] if named else None

    def has_hooks_of_its_own(self):
        """The repo keeps its hooks in a folder it tracks, as mainline does,
        and each one says it ran."""
        (self.checkout / "hooks").mkdir()
        for name in ("pre-commit", "commit-msg", "pre-push"):
            self._script(self.checkout / "hooks" / name, f'#!/bin/sh\necho {name} >> "$ROOM/hooks ran"\n')
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "hooks")
        self.git("config", "core.hooksPath", "hooks")
        self.first = self.head()

    def hooks_ran(self):
        ran = self.room / "hooks ran"
        return ran.read_text().split() if ran.exists() else []

    def hooks_path(self):
        found = subprocess.run(["git", "-C", str(self.checkout), "config", "--get", "core.hooksPath"], check=False,
                               capture_output=True, text=True)
        return found.stdout.strip() or None

    def scenario_is_red(self, word="cards", scenario="Pay by card"):
        """A scenario whose test has been seen to fail."""
        self.tester_will_test_for(word)
        assert self.red(scenario) == 0, self.output

    # What can be seen afterwards.

    def said(self, words):
        return words in self.output

    def asked(self):
        """Each question the cycle last gave the main agent for the
        developer, with the answers they pick from and what follows each."""
        questions = []
        for line in self.output.splitlines():
            if line.startswith("Question: "):
                questions.append({"question": line.removeprefix("Question: ").strip(), "answers": []})
            elif line.startswith("Answer: ") and questions:
                questions[-1]["answers"].append({"answer": line.removeprefix("Answer: ").strip(), "then": ""})
            elif line.startswith("  then: ") and questions and questions[-1]["answers"]:
                questions[-1]["answers"][-1]["then"] = line.removeprefix("  then: ").strip()
        return questions

    def versions_shown(self):
        """Both versions the cycle last showed of each file in a rebase
        conflict, trunk's and the story's, each by its lines."""
        shown, lines = {}, None
        for line in self.output.splitlines():
            named = re.fullmatch(r"  (Trunk|The story)'s version of (.+):", line)
            if named:
                lines = shown.setdefault(named.group(2), {})[named.group(1).lower().split()[-1]] = []
            elif lines is not None and line.startswith("    "):
                lines.append(line[4:])
            else:
                lines = None
        return shown

    def has_the_agent_recommend_one(self):
        """Whether the cycle last told the main agent to say, with the
        question, which of the answers it recommends."""
        return bool(re.search(r"^Recommend: .*\(Recommended\)", self.output, re.MULTILINE))

    def why_it_stopped(self):
        """What the cycle itself last said of why it stopped, with what it
        asks, apart from anything a run printed before that."""
        return self.output[self.output.rfind("mainline-cycle: "):] if "mainline-cycle: " in self.output else ""

    def steps_the_answers_name(self):
        """Each step of the cycle's that an answer to its last question
        leads to."""
        return {step for asked in self.asked() for answer in asked["answers"]
                for step in re.findall(r"mainline-cycle (\w+)", answer["then"])}

    def step_it_is_on(self):
        """The step the cycle last said the story is on."""
        named = re.search(r"^Step: (\S+)$", self.output, re.MULTILINE)
        return named.group(1) if named else None

    def still_owed(self):
        """What the cycle last said the story still owes, each by its kind,
        in the order it gave them."""
        return re.findall(r"^  (\w+): ", self.output.partition("Still owed:")[2], re.MULTILINE)

    def steps_it_can_take(self):
        """The steps the cycle last said can be taken now, or none if it
        named none."""
        named = re.search(r"^Steps it can take now: (.+)$", self.output, re.MULTILINE)
        return set(named.group(1).rstrip(".").split(", ")) if named else set()

    def runs(self, capability):
        """Each run of that specialist."""
        log = self.room / "runs.jsonl"
        runs = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return [run for run in runs if run["capability"] == capability]

    def not_tracked(self):
        """The files in the checkout that git neither tracks nor ignores:
        those nobody staged or committed."""
        return self.git("ls-files", "--others", "--exclude-standard").split()

    def changed(self):
        """The paths that differ from the last commit."""
        return sorted(line[3:] for line in self.git("status", "--porcelain", "-uall").splitlines())

    def commits(self):
        """The message of each commit since the start, oldest first."""
        return [message.strip() for message in
                self.git("log", "--reverse", "--format=%B%x00", f"{self.first}..HEAD").split("\0") if message.strip()]

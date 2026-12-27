"""How the Grok plugin steps do their work. The plugin is the real one
from this repo, installed into a temporary Grok config folder. Mainline
is stood in for by an OAuth-gated MCP endpoint at Mainline's real address."""

import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

from drivers.shop import LAUNCHER, TOP, Shop

PLUGIN_SOURCE = TOP / "plugins" / "grok" / "mainline"
MAINLINE_MCP_URL = "https://mainline.dev/mcp"
MAINLINE_TOOLS = [
    "list_maps",
    "get_map",
    "get_story",
    "get_feature_file",
    "get_import_format",
    "read_docs",
]
MAINLINE_WRITE_TOOLS = MAINLINE_TOOLS + [
    "claim_next_story",
    "start_story",
    "get_job",
    "record_run",
    "record_run_start",
    "wait_for_person",
    "ready_for_walkthrough",
]


class StandInMainlineMCP:
    """Stand-in for Mainline's Streamable HTTP MCP server: refuses tools/list
    until an OAuth sign-in has authorised a bearer token for Mainline's own
    address."""

    def __init__(self):
        self.url = MAINLINE_MCP_URL
        self.offered = list(MAINLINE_TOOLS)
        self.tokens = set()

    def request_tools(self, url, bearer_token=None):
        if url != self.url:
            return 404, {"error": "unknown server"}
        if not bearer_token or bearer_token not in self.tokens:
            return 401, {"error": "oauth_required", "authorization_endpoint": "https://mainline.dev/oauth/authorize"}
        return 200, {"tools": [{"name": name} for name in self.offered]}

    def complete_oauth(self, url, write=False):
        if url != self.url:
            return None
        token = "oauth-token-mainline"
        self.tokens.add(token)
        if write:
            self.offered = list(MAINLINE_WRITE_TOOLS)
        return token

    def tester_job(self, play):
        """Mainline's answer to get_job for the tester. The default play has
        no tester, so the job is refused."""
        if not play.get("tester"):
            return None, "This play has no tester."
        return {"capability": "tester"}, None


# Stand-in HTTP handler injected into the child process for machine-check so it
# never reaches the live network, while still running the real installed script
# and recording the exact script path that executed.
MACHINE_CHECK_STANDIN = """
import io, json, os, pathlib, sys, urllib.request

class _FakeAnswer(io.BytesIO):
    status = 201
    def __enter__(self): return self
    def __exit__(self, *_): return False

_orig = urllib.request.urlopen
def _urlopen(req, *args, **kwargs):
    if getattr(req, "full_url", "") == "https://mainline.dev/api/machine-checks":
        log = os.environ.get("GROK_TEST_LOG")
        if log:
            pathlib.Path(log).write_text(json.dumps({
                "script": str(pathlib.Path(sys.argv[0]).resolve()),
                "url": req.full_url,
                "body": json.loads(req.data.decode()),
            }))
        return _FakeAnswer(b'{"checks": "recorded"}')
    return _orig(req, *args, **kwargs)

urllib.request.urlopen = _urlopen
"""


class GrokDriver:
    def install_plugin_in_grok(self):
        room = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.to_close.append(type("Room", (), {"close": staticmethod(lambda: shutil.rmtree(room))})())
        self._grok_room = room
        self._grok_mainline = StandInMainlineMCP()
        self._grok_mcp_settings = {}
        self._grok_connected = False
        self._grok_listed_tools = []

        if not PLUGIN_SOURCE.is_dir():
            raise AssertionError(f"native Grok plugin not found at {PLUGIN_SOURCE}")

        installed = room / "plugins" / "mainline"
        shutil.copytree(PLUGIN_SOURCE, installed)
        self._grok_plugin = installed

        manifest_path = installed / "plugin.json"
        if not manifest_path.is_file():
            raise AssertionError("native Grok plugin is missing plugin.json at plugin root")
        manifest = json.loads(manifest_path.read_text())
        if manifest.get("name") != "mainline":
            raise AssertionError(f"unexpected plugin name: {manifest.get('name')!r}")

        mcp_file = installed / ".mcp.json"
        if mcp_file.is_file():
            config = json.loads(mcp_file.read_text())
            self._grok_installed_servers = dict(config.get("mcpServers") or {})
        else:
            self._grok_installed_servers = {}

    def open_grok_mcp_settings(self):
        self._grok_mcp_settings = dict(self._grok_installed_servers)

    def grok_sign_in_to_mainline_with_oauth(self):
        server = self._grok_mcp_settings.get("mainline")
        if not isinstance(server, dict):
            return
        url = server.get("url") or server.get("serverUrl")
        if not isinstance(url, str) or not url or server.get("command") or server.get("headers") or server.get("env"):
            return
        status, _ = self._grok_mainline.request_tools(url)
        if status != 401:
            return
        token = self._grok_mainline.complete_oauth(url)
        if not token:
            return
        status, body = self._grok_mainline.request_tools(url, bearer_token=token)
        if status == 200:
            self._grok_connected = True
            self._grok_listed_tools = [tool["name"] for tool in body.get("tools", [])]

    def grok_is_connected_to_mainline(self):
        return self._grok_connected

    def mainline_tools_grok_lists(self):
        return list(self._grok_listed_tools)

    def grok_tools_mainline_offers(self):
        return list(self._grok_mainline.offered)

    def _grok_clean_path(self, extra=()):
        """A PATH with standard system tools (and any test stand-in folder),
        excluding any directory holding Mainline scripts so plugin scripts can
        never be resolved via PATH."""
        scripts = ("mainline-machine-check", "mainline-cycle", "mainline-specialist")
        forbidden = {str((TOP / "bin").resolve()), str((self._grok_plugin / "scripts").resolve())}
        parts = [str(folder) for folder in extra]
        for entry in os.environ.get("PATH", "").split(os.pathsep):
            if not entry:
                continue
            try:
                resolved = str(pathlib.Path(entry).resolve())
            except OSError:
                resolved = entry
            if resolved in forbidden or any(shutil.which(name, path=entry) for name in scripts):
                continue
            parts.append(entry)
        clean = os.pathsep.join(parts)
        for name in scripts:
            assert shutil.which(name, path=clean) is None, name
        return clean

    def _grok_script_from_installed_skill(self, skill_name):
        """Follows the installed skill's instructions for Grok without
        correcting them or adding anything to PATH."""
        skill_file = self._grok_plugin / "skills" / skill_name / "SKILL.md"
        if not skill_file.is_file():
            return None
        text = skill_file.read_text()
        if "Grok" not in text:
            return None
        match = re.search(r"`(\.\./\.\./scripts/[a-z0-9-]+)`", text)
        if not match:
            return None
        return (skill_file.parent / match.group(1)).resolve()

    def _grok_is_inside_installed_plugin(self, path):
        if not path:
            return False
        resolved = pathlib.Path(path).resolve()
        plugin_root = self._grok_plugin.resolve()
        try:
            resolved.relative_to(plugin_root)
        except ValueError:
            return False
        return True

    def run_machine_check_in_grok(self):
        self._grok_last_ran_plugins_script = False
        self._grok_last_script_worked = False

        script = self._grok_script_from_installed_skill("check-machine")
        if script is None or not script.is_file():
            return

        work = self._grok_room / "machine-check"
        fake_bin = work / "bin"
        site_dir = work / "site"
        fake_bin.mkdir(parents=True, exist_ok=True)
        site_dir.mkdir(parents=True, exist_ok=True)

        fake_docker = fake_bin / "docker"
        fake_docker.write_text("#!/bin/sh\nexit 0\n")
        fake_docker.chmod(0o755)
        (site_dir / "sitecustomize.py").write_text(MACHINE_CHECK_STANDIN)

        pass_file = work / "pass.json"
        pass_file.write_text(json.dumps({"url": "https://mainline.dev/api/machine-checks", "token": "pass-1"}))
        log_file = work / "ran.json"

        env = {
            **os.environ,
            "PATH": self._grok_clean_path([fake_bin]),
            "PYTHONPATH": str(site_dir),
            "GROK_TEST_LOG": str(log_file),
        }
        ran = subprocess.run([str(script), str(pass_file)], cwd=work, capture_output=True, text=True,
                             check=False, env=env)
        if not log_file.is_file():
            return
        recorded = json.loads(log_file.read_text())
        self._grok_last_ran_plugins_script = self._grok_is_inside_installed_plugin(recorded.get("script"))
        self._grok_last_script_worked = (
            ran.returncode == 0
            and "Docker: passed" in ran.stdout
            and recorded.get("body", {}).get("checks") == [{"name": "docker", "passed": True}]
        )

    def start_story_cycle_in_grok(self):
        self._grok_last_ran_plugins_script = False
        self._grok_last_script_worked = False

        script = self._grok_script_from_installed_skill("work-with-specialists")
        if script is None or not script.is_file():
            return

        shop = Shop()
        self.to_close.append(shop)
        shop.suite_is_loud("junit")
        self._grok_shop = shop
        self._grok_cycle_script = script
        job = shop._scenario_job("tester", "Pay by card", "ABC12345")
        reports = str(shop.room / "reports" / "*.xml")

        env = self._grok_cycle_env(shop)
        ran = subprocess.run(
            [str(script), "start", job, "--suite", "./suite", "--reports", reports],
            cwd=shop.checkout, capture_output=True, text=True, check=False, env=env,
        )
        hook_file = shop.checkout / ".git" / "mainline-cycle" / "hooks" / "commit-msg"
        story_file = shop.checkout / ".git" / "mainline-cycle" / "story.json"
        hook_text = hook_file.read_text() if hook_file.is_file() else ""
        self._grok_last_ran_plugins_script = (
            self._grok_is_inside_installed_plugin(script)
            and str(script) in hook_text
        )
        self._grok_last_script_worked = (
            ran.returncode == 0
            and story_file.is_file()
            and json.loads(story_file.read_text()).get("story") == "ABC12345"
        )

    def _grok_cycle_env(self, shop):
        """Environment Grok passes to shell commands: marks the Grok session
        without setting MAINLINE_AGENT and keeps plugin scripts off PATH."""
        return {
            **shop.surroundings,
            "GROK_AGENT": "1",
            "GROK_SESSION_ID": "session-1",
            "ROOM": str(shop.room),
            "PATH": self._grok_clean_path(),
        }

    def commit_scenario_in_grok(self):
        shop = self._grok_shop
        script = self._grok_cycle_script
        env = self._grok_cycle_env(shop)

        # Stand in for the Docker specialist launcher inside the temp installed
        # plugin copy so the real installed mainline-cycle runs the full
        # red -> green -> commit flow without Docker.
        launcher = script.parent / "mainline-specialist"
        launcher.write_text(LAUNCHER)
        launcher.chmod(0o755)

        shop.tester_will_test_for("cards")
        job = shop._scenario_job("tester", "Pay by card", "ABC12345")
        red = subprocess.run([str(script), "red", job], cwd=shop.checkout, capture_output=True,
                             text=True, check=False, env=env)
        assert red.returncode == 0, red.stdout + red.stderr

        shop.agent_adds("cards")
        green = subprocess.run([str(script), "green"], cwd=shop.checkout, capture_output=True,
                               text=True, check=False, env=env)
        assert green.returncode == 0, green.stdout + green.stderr

        commit = subprocess.run([str(script), "commit", "--message", "take cards"], cwd=shop.checkout,
                                capture_output=True, text=True, check=False, env=env)
        assert commit.returncode == 0, commit.stdout + commit.stderr

    def grok_scenario_commit_trailers(self):
        return [line for line in self._grok_shop.git("log", "-1", "--format=%(trailers:only,unfold)").splitlines()
                if line]

    def grok_ran_the_plugins_own_script(self):
        return bool(getattr(self, "_grok_last_ran_plugins_script", False))

    def script_grok_ran_did_its_work(self):
        return bool(getattr(self, "_grok_last_script_worked", False))

    def a_repo_on_the_default_play(self):
        shop = Shop()
        self.to_close.append(shop)
        shop.suite_is_loud("junit")
        self._grok_shop = shop
        self._grok_play = {"name": "Default play", "tester": False}
        self._grok_wrote_test = False
        self._grok_saw_fail = False
        self._grok_built = False
        self._grok_asked = False
        self._grok_history = []
        self._grok_stopped_for_walkthrough = False
        self._grok_marked_done = False

    def grok_signed_in_to_mainline_with_write_access(self):
        self.install_plugin_in_grok()
        self.open_grok_mcp_settings()
        server = self._grok_mcp_settings.get("mainline")
        if not isinstance(server, dict):
            return
        url = server.get("url") or server.get("serverUrl")
        if not isinstance(url, str) or not url or server.get("command") or server.get("headers") or server.get("env"):
            return
        status, _ = self._grok_mainline.request_tools(url)
        if status != 401:
            return
        token = self._grok_mainline.complete_oauth(url, write=True)
        if not token:
            return
        status, body = self._grok_mainline.request_tools(url, bearer_token=token)
        if status == 200:
            self._grok_connected = True
            self._grok_listed_tools = [tool["name"] for tool in body.get("tools", [])]

    def ask_grok_to_work_on_a_story(self):
        self._grok_follow_installed_skills_on_the_story()

    def grok_wrote_each_scenarios_test(self):
        return bool(getattr(self, "_grok_wrote_test", False))

    def grok_saw_the_test_fail(self):
        return bool(getattr(self, "_grok_saw_fail", False))

    def grok_built_the_scenario(self):
        return bool(getattr(self, "_grok_built", False))

    def grok_has_written_the_test_for_a_scenario_on_the_default_play(self):
        self._grok_test_already_passes = True
        shop = self._grok_shop
        shop.write("engine/pay.txt", "takes cash\ntakes cards\n")
        work = self._grok_skill_text("work-a-story")
        if self._grok_uses_specialists_for_this_story():
            return
        if "Write an executable test" not in work and "writes each scenario" not in work.lower():
            return
        shop.write("checks/cards.sh",
                   "grep -q cards engine/pay.txt || { echo 'the till refused cards'; exit 1; }\n")
        self._grok_wrote_test = True

    def the_test_passes_before_any_code_is_written(self):
        if not self._grok_wrote_test:
            return
        code = self._grok_run_shop_test("cards")
        if code != 0:
            return
        work = self._grok_skill_text("work-a-story")
        self._grok_on_a_test_that_already_passes(work)

    def grok_stops_and_asks(self):
        return bool(getattr(self, "_grok_asked", False))

    def the_storys_history_says_why(self):
        return "already_passes" in getattr(self, "_grok_history", [])

    def every_scenario_on_the_story_has_a_passing_test(self):
        self._grok_every_scenario_passes = True
        self._grok_stopped_for_walkthrough = False
        self._grok_marked_done = False

    def grok_finishes_building(self):
        if not getattr(self, "_grok_every_scenario_passes", False):
            return
        work = self._grok_skill_text("work-a-story")
        walkthrough = self._grok_skill_text("prepare-walkthrough")
        stops = "stop" in work.lower() and "prepare-walkthrough" in work
        prepares = "walkthrough" in walkthrough.lower() and "ready_for_walkthrough" in walkthrough
        never_marks = "never mark a scenario done" in work.lower() or "never mark a scenario done" in walkthrough.lower()
        self._grok_stopped_for_walkthrough = stops and prepares
        self._grok_marked_done = not never_marks

    def grok_stops_and_prepares_the_walkthrough(self):
        return bool(getattr(self, "_grok_stopped_for_walkthrough", False))

    def grok_marked_scenarios_done(self):
        return bool(getattr(self, "_grok_marked_done", False))

    def grok_with_the_mainline_plugin_installed(self):
        self.install_plugin_in_grok()

    def ask_grok_to_check_this_machine_for_mainline(self):
        skill = self._grok_skill_text("check-machine")
        self._grok_machine_results_sent = False
        if "Your machine" not in skill or "get_machine_check" not in skill:
            return
        self.run_machine_check_in_grok()
        self._grok_machine_results_sent = (
            self.grok_ran_the_plugins_own_script()
            and self.script_grok_ran_did_its_work()
        )

    def the_results_show_under_your_machine(self):
        return bool(getattr(self, "_grok_machine_results_sent", False))

    def _grok_skill_text(self, name):
        path = self._grok_plugin / "skills" / name / "SKILL.md"
        return path.read_text() if path.is_file() else ""

    def _grok_skill_keeps_default_play_on_work_a_story(self, text):
        """Whether the installed skill tells Grok to write the tests itself
        on the default play, or on a play with no tester."""
        lower = text.lower()
        names_the_play = "default play" in lower or "no tester" in lower or "play has a tester" in lower
        writes_itself = ("write" in lower and "test" in lower) or "work-a-story" in lower
        return names_the_play and writes_itself

    def _grok_uses_specialists_for_this_story(self):
        """Which skill Grok follows, from the installed skills as written.
        get_job is listed after a write sign-in."""
        work = self._grok_skill_text("work-a-story")
        specialists = self._grok_skill_text("work-with-specialists")
        get_job = "get_job" in getattr(self, "_grok_listed_tools", [])
        play = getattr(self, "_grok_play", {"tester": False})
        if not get_job:
            return False
        if not play.get("tester") and (
            self._grok_skill_keeps_default_play_on_work_a_story(work)
            or self._grok_skill_keeps_default_play_on_work_a_story(specialists)
        ):
            return False
        sends = ("work-with-specialists" in work and "get_job" in work) or (
            "instead of work-a-story" in specialists and "get_job" in specialists
        )
        return sends

    def _grok_run_shop_test(self, word="cards"):
        check = self._grok_shop.checkout / "checks" / f"{word}.sh"
        if not check.is_file():
            return None
        ran = subprocess.run(["sh", str(check)], cwd=self._grok_shop.checkout,
                             capture_output=True, text=True, check=False)
        return ran.returncode

    def _grok_follow_installed_skills_on_the_story(self):
        """Grok works the shop story by following the installed skills.
        On the specialists path the default play has no tester, so Grok
        stops. On work-a-story it writes the test, sees it fail, then builds
        when the skill says to."""
        work = self._grok_skill_text("work-a-story")
        if self._grok_uses_specialists_for_this_story():
            job, refused = self._grok_mainline.tester_job(self._grok_play)
            if refused or job is None:
                return
            return

        if "Write an executable test" not in work and "writes each scenario" not in work.lower():
            return

        shop = self._grok_shop
        already = getattr(self, "_grok_test_already_passes", False)
        if already:
            shop.write("engine/pay.txt", "takes cash\ntakes cards\n")
        shop.write("checks/cards.sh",
                   "grep -q cards engine/pay.txt || { echo 'the till refused cards'; exit 1; }\n")
        self._grok_wrote_test = True
        code = self._grok_run_shop_test("cards")
        if code == 0:
            self._grok_on_a_test_that_already_passes(work)
            return
        if code is None or code == 0:
            return
        self._grok_saw_fail = "fails" in work.lower() or "fail" in work.lower()
        if not self._grok_saw_fail:
            return
        shop.agent_adds("cards")
        self._grok_built = self._grok_run_shop_test("cards") == 0

    def _grok_on_a_test_that_already_passes(self, work):
        lower = work.lower()
        stops = "already passes" in lower or "passes before" in lower
        asks = "ask" in lower
        records = "already_passes" in work
        if stops and asks:
            self._grok_asked = True
        if records:
            self._grok_history.append("already_passes")
        self._grok_built = False

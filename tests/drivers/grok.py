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

    def complete_oauth(self, url):
        if url != self.url:
            return None
        token = "oauth-token-mainline"
        self.tokens.add(token)
        return token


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

"""How the Antigravity plugin steps do their work. The plugin is the real one
from this repo, installed into a temporary Antigravity config folder. Mainline
is stood in for by an OAuth-gated MCP endpoint at Mainline's real address."""

import json
import pathlib
import shutil
import subprocess
import tempfile

from drivers.shop import TOP

PLUGIN_SOURCE = TOP / "plugins" / "antigravity" / "mainline"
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


class AntigravityDriver:
    def install_plugin_in_antigravity(self):
        room = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.to_close.append(type("Room", (), {"close": staticmethod(lambda: shutil.rmtree(room))})())
        self._agy_room = room
        self._agy_mainline = StandInMainlineMCP()
        self._agy_mcp_settings = {}
        self._agy_connected = False
        self._agy_listed_tools = []

        if not PLUGIN_SOURCE.is_dir():
            raise AssertionError(f"native Antigravity plugin not found at {PLUGIN_SOURCE}")

        installed = room / "plugins" / "mainline"
        shutil.copytree(PLUGIN_SOURCE, installed)
        self._agy_plugin = installed

        # Validate the native plugin structure the way Antigravity loads it.
        manifest_path = installed / "plugin.json"
        if not manifest_path.is_file():
            raise AssertionError("native Antigravity plugin is missing plugin.json at plugin root")
        manifest = json.loads(manifest_path.read_text())
        if manifest.get("name") != "mainline":
            raise AssertionError(f"unexpected plugin name: {manifest.get('name')!r}")
        if (installed / "hooks" / "hooks.json").exists():
            raise AssertionError("hooks/hooks.json is ignored by Antigravity; hooks.json must be at plugin root")

        agy = shutil.which("agy")
        if agy:
            ran = subprocess.run([agy, "plugin", "validate", str(installed), "--strict"],
                                 capture_output=True, text=True, check=False)
            if ran.returncode != 0:
                raise AssertionError(f"agy plugin validate --strict failed:\n{ran.stdout}{ran.stderr}")

        # Antigravity discovers MCP servers from the plugin's root mcp_config.json.
        mcp_file = installed / "mcp_config.json"
        if mcp_file.is_file():
            config = json.loads(mcp_file.read_text())
            self._agy_installed_servers = dict(config.get("mcpServers") or {})
        else:
            self._agy_installed_servers = {}

    def open_antigravity_mcp_settings(self):
        self._agy_mcp_settings = dict(self._agy_installed_servers)

    def sign_in_to_mainline_with_oauth(self):
        server = self._agy_mcp_settings.get("mainline")
        if not isinstance(server, dict):
            return
        url = server.get("url") or server.get("serverUrl")
        # Must use Streamable HTTP url without manual tokens or headers.
        if not isinstance(url, str) or not url or server.get("command") or server.get("headers") or server.get("env"):
            return
        # Unauthenticated request must require OAuth before tools are listed.
        status, _ = self._agy_mainline.request_tools(url)
        if status != 401:
            return
        token = self._agy_mainline.complete_oauth(url)
        if not token:
            return
        status, body = self._agy_mainline.request_tools(url, bearer_token=token)
        if status == 200:
            self._agy_connected = True
            self._agy_listed_tools = [tool["name"] for tool in body.get("tools", [])]

    def antigravity_is_connected_to_mainline(self):
        return self._agy_connected

    def mainline_tools_antigravity_lists(self):
        return list(self._agy_listed_tools)

    def tools_mainline_offers(self):
        return list(self._agy_mainline.offered)

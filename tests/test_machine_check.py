"""The machine check: it looks at what the team's agents need on this
machine, Docker for now, and sends what it found to Mainline, with the pass
get_machine_check gave. A fake docker on PATH stands in for the real one,
and a stand-in for Mainline answers what a test tells it to."""

import contextlib
import http.server
import importlib.machinery
import importlib.util
import io
import json
import os
import pathlib
import stat
import tempfile
import threading
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "bin" / "mainline-machine-check"


def load():
    loader = importlib.machinery.SourceFileLoader("mainline_machine_check", str(SCRIPT))
    spec = importlib.util.spec_from_loader("mainline_machine_check", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class Machine:
    """A machine with docker as a test says, a pass saved to a file, and a
    Mainline that keeps what it is sent."""

    def __init__(self, test):
        self.room = pathlib.Path(tempfile.mkdtemp())
        self.bin = self.room / "bin"
        self.bin.mkdir()
        test.addCleanup(lambda: __import__("shutil").rmtree(self.room))
        self.check = load()
        self.sent = []
        self.answer = (201, {"checks": "recorded"})
        path = os.environ.get("PATH")
        os.environ["PATH"] = str(self.bin)
        test.addCleanup(lambda: os.environ.__setitem__("PATH", path))

    def docker(self, exits):
        fake = self.bin / "docker"
        fake.write_text("#!/bin/sh\nexit %d\n" % exits)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)

    def pass_for(self, url="https://mainline.dev/api/machine-checks"):
        given = self.room / "pass.json"
        given.write_text(json.dumps({"url": url, "token": "the-pass"}))
        return str(given)

    def mainline(self, url, token, body):
        self.sent.append({"url": url, "token": token, "body": json.loads(body)})
        return self.answer

    def runs(self, given):
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = self.check.main([given], send=self.mainline)
        return code, said.getvalue()


class TheDockerCheck(unittest.TestCase):
    def setUp(self):
        self.machine = Machine(self)

    def test_docker_running_passes(self):
        self.machine.docker(exits=0)

        self.assertEqual({"name": "docker", "passed": True}, self.machine.check.check_docker())

    def test_docker_missing_says_to_install_it(self):
        found = self.machine.check.check_docker()

        self.assertFalse(found["passed"])
        self.assertIn("not installed", found["problem"])
        self.assertIn("Install Docker", found["fix"])

    def test_docker_stopped_says_to_start_it(self):
        self.machine.docker(exits=1)

        found = self.machine.check.check_docker()

        self.assertFalse(found["passed"])
        self.assertIn("not running", found["problem"])
        self.assertIn("Start Docker", found["fix"])


class SendingToMainline(unittest.TestCase):
    def setUp(self):
        self.machine = Machine(self)

    def test_sends_each_check_with_the_pass_to_mainline(self):
        self.machine.docker(exits=0)

        code, _ = self.machine.runs(self.machine.pass_for())

        self.assertEqual(0, code)
        self.assertEqual([{"url": "https://mainline.dev/api/machine-checks", "token": "the-pass",
                           "body": {"checks": [{"name": "docker", "passed": True}]}}], self.machine.sent)

    def test_a_failed_check_is_sent_too_and_said_with_its_fix(self):
        self.machine.docker(exits=1)

        code, said = self.machine.runs(self.machine.pass_for())

        self.assertEqual(1, code)
        self.assertFalse(self.machine.sent[0]["body"]["checks"][0]["passed"])
        self.assertIn("Start Docker", said)

    def test_sends_to_dev_mainline_too(self):
        self.machine.docker(exits=0)

        self.machine.runs(self.machine.pass_for("https://dev.mainline.dev/api/machine-checks"))

        self.assertEqual(1, len(self.machine.sent))

    def test_sends_nothing_to_an_address_that_is_not_mainlines(self):
        self.machine.docker(exits=0)

        code, said = self.machine.runs(self.machine.pass_for("https://mainline.dev.example.com/api/machine-checks"))

        self.assertEqual(3, code)
        self.assertEqual([], self.machine.sent)
        self.assertIn("not Mainline's", said)

    def test_never_prints_the_pass(self):
        self.machine.docker(exits=0)

        _, said = self.machine.runs(self.machine.pass_for())

        self.assertNotIn("the-pass", said)

    def test_an_out_of_date_pass_says_how_to_get_another(self):
        self.machine.docker(exits=0)
        self.machine.answer = (401, {"error": "expired", "fix": "Ask for a new one with get_machine_check."})

        code, said = self.machine.runs(self.machine.pass_for())

        self.assertEqual(2, code)
        self.assertIn("get_machine_check", said)

    def test_a_pass_that_cannot_be_read_sends_nothing(self):
        broken = self.machine.room / "broken.json"
        broken.write_text("not json")

        code, said = self.machine.runs(str(broken))

        self.assertEqual(3, code)
        self.assertEqual([], self.machine.sent)
        self.assertIn("could not be read", said)


class OverTheWire(unittest.TestCase):
    """The real send, to a server on this machine."""

    def setUp(self):
        self.heard = heard = []

        class Mainline(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                heard.append({"headers": dict(self.headers), "body": json.loads(body)})
                self.send_response(201)
                self.end_headers()
                self.wfile.write(b'{"checks": "recorded"}')

            def log_message(self, *_):
                pass

        self.server = http.server.HTTPServer(("127.0.0.1", 0), Mainline)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def test_says_who_it_is_since_cloudflare_refuses_pythons_own_name(self):
        status, said = load().send("http://127.0.0.1:%d/" % self.server.server_port, "the-pass", '{"checks": []}')

        self.assertEqual((201, {"checks": "recorded"}), (status, said))
        self.assertEqual("mainline-machine-check", self.heard[0]["headers"]["User-Agent"])
        self.assertEqual("Bearer the-pass", self.heard[0]["headers"]["Authorization"])


if __name__ == "__main__":
    unittest.main()

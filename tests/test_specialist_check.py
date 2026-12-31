"""The machine check of each specialist: with the key kept on this machine,
it asks the specialist's provider for its model once, offering it a file
tool, and tells Mainline whether the key, the connection, the model and the
tools worked, and never the key. A stand-in answers for the provider."""

import contextlib
import io
import json
import os
import pathlib
import stat
import tempfile
import unittest

from test_machine_check import load

KEY = "sk-the-key-0123456789"


class Machine:
    """A machine with Docker running, a key for each provider a test gives
    one, and a provider that answers as the test says."""

    def __init__(self, test, specialists):
        self.room = pathlib.Path(tempfile.mkdtemp())
        test.addCleanup(lambda: __import__("shutil").rmtree(self.room))
        bin_ = self.room / "bin"
        bin_.mkdir()
        docker = bin_ / "docker"
        docker.write_text("#!/bin/sh\nexit 0\n")
        docker.chmod(docker.stat().st_mode | stat.S_IEXEC)
        path = os.environ.get("PATH")
        os.environ["PATH"] = str(bin_)
        test.addCleanup(lambda: os.environ.__setitem__("PATH", path))
        self.check = load()
        self.keys = {}
        self.asked = []
        self.answer = (200, called_the_tool())
        self.sent = []
        self.given = self.room / "pass.json"
        self.given.write_text(json.dumps({"url": "https://mainline.dev/api/machine-checks", "token": "the-pass",
                                          "specialists": specialists}))

    def provider(self, url, headers, body):
        self.asked.append({"url": url, "headers": headers, "body": body})
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    def mainline(self, url, token, body):
        self.sent.append(json.loads(body))
        return 201, {"checks": "recorded"}

    def runs(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = self.check.main([str(self.given)], send=self.mainline, ask=self.provider,
                                   key_for=self.keys.get)
        self.said = said.getvalue()
        return code

    def found(self, capability="tester"):
        specialist = next(each for each in self.sent[0]["specialists"] if each["capability"] == capability)
        return {check["name"]: check for check in specialist["checks"]}


def tester(provider="anthropic", model="claude-opus-5-5"):
    return {"capability": "tester", "provider": provider, "model": model}


def called_the_tool(fmt="anthropic"):
    if fmt == "anthropic":
        return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": "1", "name": "read_file",
                                                         "input": {"path": "hello.txt"}}]}
    return {"status": "completed", "output": [{"type": "function_call", "call_id": "1", "name": "read_file",
                                               "arguments": '{"path": "hello.txt"}'}]}


def answered_in_words(fmt="anthropic"):
    if fmt == "anthropic":
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text": "Hello."}]}
    return {"status": "completed", "output": [{"type": "message", "content": [{"type": "output_text", "text": "Hi"}]}]}


def results(found):
    return {name: check["passed"] for name, check in found.items()}


class EachSpecialistIsChecked(unittest.TestCase):
    def test_a_model_that_uses_the_tool_passes_every_check(self):
        machine = Machine(self, [tester()])
        machine.keys["anthropic-console"] = KEY

        self.assertEqual(0, machine.runs())
        self.assertEqual({"key": True, "connection": True, "model": True, "tools": True}, results(machine.found()))
        self.assertEqual({"capability": "tester", "provider": "anthropic", "model": "claude-opus-5-5"},
                         {k: v for k, v in machine.sent[0]["specialists"][0].items() if k != "checks"})

    def test_asks_anthropic_for_the_model_with_a_file_tool_and_the_key_alone(self):
        machine = Machine(self, [tester()])
        machine.keys["anthropic-console"] = KEY

        machine.runs()

        asked = machine.asked[0]
        self.assertEqual("https://api.anthropic.com/v1/messages", asked["url"])
        self.assertEqual(KEY, asked["headers"]["x-api-key"])
        self.assertEqual("claude-opus-5-5", asked["body"]["model"])
        self.assertEqual(["read_file"], [tool["name"] for tool in asked["body"]["tools"]])

    def test_asks_deepseek_in_anthropics_format_with_its_own_key(self):
        machine = Machine(self, [tester("deepseek", "deepseek-flash")])
        machine.keys["deepseek"] = KEY

        self.assertEqual(0, machine.runs())
        asked = machine.asked[0]
        self.assertEqual("https://api.deepseek.com/anthropic/v1/messages", asked["url"])
        self.assertEqual(KEY, asked["headers"]["x-api-key"])
        self.assertEqual("deepseek-flash", asked["body"]["model"])
        self.assertTrue(results(machine.found())["tools"])

    def test_asks_openrouter_in_openais_format_keeping_no_data(self):
        machine = Machine(self, [tester("openrouter", "acme/coder")])
        machine.keys["openrouter"] = KEY
        machine.answer = (200, called_the_tool("responses"))

        self.assertEqual(0, machine.runs())
        asked = machine.asked[0]
        self.assertEqual("https://openrouter.ai/api/v1/responses", asked["url"])
        self.assertEqual("Bearer " + KEY, asked["headers"]["authorization"])
        self.assertEqual({"data_collection": "deny"}, asked["body"]["provider"])
        self.assertEqual(["read_file"], [tool["name"] for tool in asked["body"]["tools"]])
        self.assertTrue(results(machine.found())["tools"])

    def test_asks_openai_with_its_own_key(self):
        machine = Machine(self, [tester("openai", "gpt-coder")])
        machine.keys["openai"] = KEY
        machine.answer = (200, called_the_tool("responses"))

        machine.runs()

        self.assertEqual("https://api.openai.com/v1/responses", machine.asked[0]["url"])
        self.assertNotIn("provider", machine.asked[0]["body"])

    def test_checks_each_specialist_once_and_docker_too(self):
        machine = Machine(self, [tester(), {"capability": "builder", "provider": "anthropic", "model": "claude-x"}])
        machine.keys["anthropic-console"] = KEY

        machine.runs()

        self.assertEqual(["claude-opus-5-5", "claude-x"], [asked["body"]["model"] for asked in machine.asked])
        self.assertEqual(["docker"], [check["name"] for check in machine.sent[0]["checks"]])

    def test_a_pass_from_an_older_mainline_checks_docker_alone(self):
        machine = Machine(self, [])
        given = json.loads(machine.given.read_text())
        del given["specialists"]
        machine.given.write_text(json.dumps(given))

        self.assertEqual(0, machine.runs())
        self.assertEqual([], machine.asked)
        self.assertEqual({"checks": [{"name": "docker", "passed": True}]}, machine.sent[0])


class WhatFailsSaysHowToFixIt(unittest.TestCase):
    def setUp(self):
        self.machine = Machine(self, [tester()])
        self.machine.keys["anthropic-console"] = KEY

    def test_no_key_on_this_machine_asks_nothing_and_says_where_to_keep_one(self):
        del self.machine.keys["anthropic-console"]

        self.assertEqual(1, self.machine.runs())
        self.assertEqual([], self.machine.asked)
        key = self.machine.found()["key"]
        self.assertFalse(key["passed"])
        self.assertIn("no API key", key["problem"])
        self.assertIn("anthropic-console", key["fix"])
        self.assertEqual(["key"], list(self.machine.found()))

    def test_a_refused_key_fails_the_key_and_checks_nothing_after(self):
        self.machine.answer = (401, {"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}})

        self.assertEqual(1, self.machine.runs())
        found = self.machine.found()
        self.assertEqual({"key": False, "connection": True}, results(found))
        self.assertIn("refused", found["key"]["problem"])
        self.assertIn("new key", found["key"]["fix"])

    def test_no_answer_fails_the_connection(self):
        self.machine.answer = OSError("no route to host")

        self.assertEqual(1, self.machine.runs())
        found = self.machine.found()
        self.assertEqual({"connection": False}, results(found))
        self.assertIn("network", found["connection"]["fix"])

    def test_a_busy_provider_fails_the_connection(self):
        self.machine.answer = (529, {"error": {"message": "Overloaded"}})

        self.machine.runs()

        self.assertEqual({"key": True, "connection": False}, results(self.machine.found()))

    def test_a_model_the_provider_does_not_have_fails_the_model(self):
        self.machine.answer = (404, {"error": {"type": "not_found_error", "message": "model: claude-opus-5-5"}})

        self.machine.runs()

        found = self.machine.found()
        self.assertEqual({"key": True, "connection": True, "model": False}, results(found))
        self.assertIn("claude-opus-5-5", found["model"]["problem"])
        self.assertIn("settings in Mainline", found["model"]["fix"])

    def test_a_model_named_wrongly_for_openrouter_fails_the_model(self):
        machine = Machine(self, [tester("openrouter", "acme/nothing")])
        machine.keys["openrouter"] = KEY
        machine.answer = (400, {"error": {"message": "acme/nothing is not a valid model ID"}})

        machine.runs()

        self.assertFalse(machine.found()["model"]["passed"])

    def test_a_model_served_without_tools_fails_the_tools(self):
        machine = Machine(self, [tester("openrouter", "acme/chatty")])
        machine.keys["openrouter"] = KEY
        machine.answer = (404, {"error": {"message": "No endpoints found that support tool use."}})

        machine.runs()

        self.assertEqual({"key": True, "connection": True, "model": True, "tools": False}, results(machine.found()))

    def test_a_model_that_answers_without_the_tool_fails_the_tools(self):
        self.machine.answer = (200, answered_in_words())

        self.assertEqual(1, self.machine.runs())
        tools = self.machine.found()["tools"]
        self.assertFalse(tools["passed"])
        self.assertIn("specialist's work", tools["problem"])
        self.assertIn("use tools", tools["fix"])

    def test_says_each_result_with_its_fix(self):
        self.machine.answer = (401, {"error": {"message": "invalid"}})

        self.machine.runs()

        self.assertIn("Tester", self.machine.said)
        self.assertIn("new key", self.machine.said)


class TheKeyStaysHere(unittest.TestCase):
    def test_the_key_is_never_sent_to_mainline_or_printed_even_when_the_provider_repeats_it(self):
        machine = Machine(self, [tester()])
        machine.keys["anthropic-console"] = KEY
        machine.answer = (400, {"error": {"message": "bad request for key " + KEY}})

        machine.runs()

        self.assertNotIn(KEY, json.dumps(machine.sent))
        self.assertNotIn(KEY, machine.said)

    def test_the_key_is_read_from_the_keychain_service_the_launcher_uses(self):
        check = load()

        self.assertEqual({"anthropic": "anthropic-console", "deepseek": "deepseek", "openai": "openai",
                          "openrouter": "openrouter"},
                         {name: provider["service"] for name, provider in check.PROVIDERS.items()})


if __name__ == "__main__":
    unittest.main()

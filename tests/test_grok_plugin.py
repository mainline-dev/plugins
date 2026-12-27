"""The Grok plugin README says what the plugin connects to and runs, as the
other plugins' READMEs do, so a developer can see what install with --trust
turns on."""

import pathlib
import unittest

TOP = pathlib.Path(__file__).resolve().parent.parent
README = TOP / "plugins" / "grok" / "mainline" / "README.md"


class TheGrokPluginReadmeSaysWhatItRuns(unittest.TestCase):
    def test_the_readme_says_what_the_plugin_connects_to_and_runs(self):
        text = README.read_text()

        self.assertIn("## What it connects to and runs", text)
        self.assertIn("https://mainline.dev/mcp", text)
        self.assertIn("hook", text)
        self.assertIn("keychain", text)
        self.assertIn("Docker", text)
        self.assertIn("--trust", text)


if __name__ == "__main__":
    unittest.main()

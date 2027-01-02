"""What scripts/sync puts in each app's plugin from the shared folders."""

import pathlib
import shutil
import subprocess
import tempfile
import unittest

TOP = pathlib.Path(__file__).resolve().parent.parent
APPS = ("claude", "codex", "antigravity", "grok")


class CopiesTheSharedFolders(unittest.TestCase):
    def setUp(self):
        room = tempfile.TemporaryDirectory()
        self.addCleanup(room.cleanup)
        self.repo = pathlib.Path(room.name)
        (self.repo / "scripts").mkdir()
        shutil.copy(TOP / "scripts" / "sync", self.repo / "scripts" / "sync")
        for app in APPS:
            self.write(f"plugins/{app}/mainline/README.md", app)
        self.write("skills/next/SKILL.md", "Take the next story")
        self.write("assets/icon.svg", "<svg/>")
        self.write("bin/mainline-cycle", "#!/bin/sh\n").chmod(0o755)
        self.git("init", "-q")
        self.git("add", ".")
        self.syncs()
        self.git("add", ".")

    def write(self, name, text):
        file = self.repo / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        return file

    def git(self, *words):
        subprocess.run(["git", *words], cwd=self.repo, check=True, capture_output=True)

    def syncs(self, *words):
        return subprocess.run(["sh", "scripts/sync", *words], cwd=self.repo, check=False, capture_output=True, text=True)

    def in_each_plugin(self, name):
        return [(self.repo / "plugins" / app / "mainline" / name).exists() for app in APPS]

    def test_every_plugin_gets_what_git_has_with_the_edits_not_yet_committed(self):
        self.write("skills/next/SKILL.md", "Take the oldest story")
        ran = self.syncs()

        self.assertEqual(ran.returncode, 0, ran.stderr)
        for app in APPS:
            plugin = self.repo / "plugins" / app / "mainline"
            self.assertEqual((plugin / "skills/next/SKILL.md").read_text(), "Take the oldest story")
            self.assertTrue((plugin / "scripts/mainline-cycle").stat().st_mode & 0o100)

    def test_a_draft_git_does_not_track_goes_in_no_plugin_and_is_named(self):
        self.write("skills/draft/SKILL.md", "Not ready")
        ran = self.syncs()

        self.assertEqual(self.in_each_plugin("skills/draft/SKILL.md"), [False] * 4)
        self.assertIn("skills/draft/SKILL.md", ran.stderr)

    def test_a_new_skill_goes_in_every_plugin_once_it_is_added_to_git(self):
        self.write("skills/new/SKILL.md", "Ready")
        self.git("add", "skills/new")
        self.syncs()

        self.assertEqual(self.in_each_plugin("skills/new/SKILL.md"), [True] * 4)

    def test_a_skill_taken_out_goes_from_every_plugin(self):
        shutil.rmtree(self.repo / "skills/next")
        self.syncs()

        self.assertEqual(self.in_each_plugin("skills/next/SKILL.md"), [False] * 4)

    def test_the_check_passes_with_a_draft_there(self):
        self.write("skills/draft/SKILL.md", "Not ready")

        self.assertEqual(self.syncs("--check").returncode, 0)

    def test_the_check_refuses_a_plugin_that_differs(self):
        self.write("plugins/grok/mainline/skills/draft/SKILL.md", "Not ready")
        ran = self.syncs("--check")

        self.assertEqual(ran.returncode, 1)
        self.assertIn("plugins/grok/mainline/skills differs", ran.stderr)

    def test_outside_git_no_plugin_is_touched(self):
        shutil.rmtree(self.repo / ".git")
        ran = self.syncs()

        self.assertNotEqual(ran.returncode, 0)
        self.assertEqual(self.in_each_plugin("skills/next/SKILL.md"), [True] * 4)


if __name__ == "__main__":
    unittest.main()

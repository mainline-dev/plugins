"""The launcher's own tests work in temporary folders. They take them away
when they end, and never work in the folder they were run from instead."""

import os
import pathlib
import subprocess
import tempfile
import unittest

LAUNCHER_TESTS = pathlib.Path(__file__).resolve().parent / "launcher"


class TheLaunchersTestsTidyUp(unittest.TestCase):
    def setUp(self):
        room = tempfile.TemporaryDirectory()
        self.addCleanup(room.cleanup)
        self.room = pathlib.Path(room.name).resolve()
        for folder in ("bin", "made", "here"):
            (self.room / folder).mkdir()

    def run_with_mktemp(self, script):
        """Runs them from an empty folder, with that as mktemp."""
        stand_in = self.room / "bin" / "mktemp"
        stand_in.write_text(f"#!/bin/sh\n{script}\n")
        stand_in.chmod(0o755)
        return subprocess.run(["sh", str(LAUNCHER_TESTS)], cwd=self.room / "here", check=False, capture_output=True,
                              text=True, env={**os.environ, "PATH": f"{self.room / 'bin'}:{os.environ['PATH']}"})

    def test_nothing_is_left_once_they_end(self):
        ran = self.run_with_mktemp(f'mkdir "{self.room}/made/$$" && echo "{self.room}/made/$$"')

        self.assertEqual(0, ran.returncode, ran.stderr[-2000:])
        self.assertEqual([], os.listdir(self.room / "made"))

    def test_they_stop_when_they_can_make_no_folder(self):
        ran = self.run_with_mktemp("exit 1")

        self.assertNotEqual(0, ran.returncode)
        self.assertNotIn("TEST", ran.stdout)
        self.assertEqual([], os.listdir(self.room / "here"))


if __name__ == "__main__":
    unittest.main()

"""The software-engineering plugin's own checks, run on this repository:
the release notes and version mentions, the README's layout, and that
nothing private is written down. Skipped where the plugin isn't
installed (the scripts live outside this repository)."""

import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skill_scripts  # noqa: E402

ROOT = skill_scripts.ROOT
SCRIPTS = skill_scripts.scripts_dir()


class PluginChecksTest(unittest.TestCase):

    def run_check(self, name):
        if SCRIPTS is None or not os.path.isfile(os.path.join(SCRIPTS, name)):
            self.skipTest(f"the software-engineering plugin's {name} isn't installed")
        result = subprocess.run([sys.executable, os.path.join(SCRIPTS, name)], cwd=ROOT,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_release_notes_and_version_mentions_agree(self):
        self.run_check("check_release.py")

    def test_the_readme_follows_the_template(self):
        self.run_check("check_readme.py")

    def test_nothing_private_here(self):
        self.run_check("check_privacy.py")


if __name__ == "__main__":
    unittest.main()

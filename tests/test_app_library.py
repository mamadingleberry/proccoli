"""The shared library Proccoli depends on: found, and new enough."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))


def needed_version():
    with open(os.path.join(ROOT, "packaging", "app-library-version")) as f:
        return f.read().strip()


def as_numbers(version):
    """``0.5.1+dev.2026…`` -> (0, 5, 1): the release a build belongs to."""
    return tuple(int(part) for part in version.split("+")[0].split(".")[:3])


def library_missing_is_a_failure(environ):
    """On CI the library is checked out, so its absence is a broken setup, not a skip."""
    return bool(environ.get("CI"))


def workflow_text():
    with open(os.path.join(ROOT, ".github", "workflows", "check.yml")) as f:
        return f.read()


class AppLibraryTest(unittest.TestCase):
    def library(self):
        """The library module, or a skip (a failure on CI) when there's none."""
        try:
            import mamadingleberry_app
        except ImportError:
            if library_missing_is_a_failure(os.environ):
                self.fail("CI didn't put the mamadingleberry-app library on the path")
            self.skipTest("the mamadingleberry-app library isn't installed or beside "
                          "the checkout (../mamadingleberry-app)")
        return mamadingleberry_app

    def test_a_missing_library_fails_only_on_ci(self):
        self.assertTrue(library_missing_is_a_failure({"CI": "true"}))
        self.assertFalse(library_missing_is_a_failure({}))

    def test_ci_checks_out_the_needed_library_release(self):
        text = workflow_text()
        self.assertIn("repository: mamadingleberry/mamadingleberry-app", text)
        self.assertIn("packaging/app-library-version", text)
        self.assertIn("ref: v${{ steps.library.outputs.version }}", text)
        self.assertIn("ssh-key: ${{ secrets.APP_LIBRARY_DEPLOY_KEY }}", text)
        self.assertIn("persist-credentials: false", text)
        self.assertRegex(text, r"make check .*APP_LIBRARY=")

    def test_the_needed_version_is_a_release(self):
        self.assertRegex(needed_version(), r"^\d+\.\d+\.\d+$")

    def test_a_dev_build_counts_as_its_release(self):
        self.assertEqual(as_numbers("0.5.1+dev.20261203T1719.d8b9308"), (0, 5, 1))
        self.assertGreater(as_numbers("0.10.0"), as_numbers("0.9.2"))

    def test_the_library_found_is_new_enough(self):
        mamadingleberry_app = self.library()
        self.assertGreaterEqual(as_numbers(mamadingleberry_app.__version__),
                                as_numbers(needed_version()))

    def test_the_library_core_needs_no_display(self):
        self.library()
        import subprocess
        code = ("import sys, mamadingleberry_app.core.units\n"
                "sys.exit('gi.repository.Gtk' in sys.modules)")
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                              env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)})
        self.assertEqual(done.returncode, 0, done.stderr)

if __name__ == "__main__":
    unittest.main()

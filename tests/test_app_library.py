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


class AppLibraryTest(unittest.TestCase):
    def test_the_needed_version_is_a_release(self):
        self.assertRegex(needed_version(), r"^\d+\.\d+\.\d+$")

    def test_a_dev_build_counts_as_its_release(self):
        self.assertEqual(as_numbers("0.5.1+dev.20261203T1719.d8b9308"), (0, 5, 1))
        self.assertGreater(as_numbers("0.10.0"), as_numbers("0.9.2"))

    def test_the_library_found_is_new_enough(self):
        try:
            import mamadingleberry_app
        except ImportError:
            self.skipTest("the mamadingleberry-app library isn't installed or beside "
                          "the checkout (../mamadingleberry-app)")
        self.assertGreaterEqual(as_numbers(mamadingleberry_app.__version__),
                                as_numbers(needed_version()))

    def test_the_library_core_needs_no_display(self):
        try:
            import mamadingleberry_app  # noqa: F401
        except ImportError:
            self.skipTest("the mamadingleberry-app library isn't installed or beside "
                          "the checkout (../mamadingleberry-app)")
        import subprocess
        code = ("import sys, mamadingleberry_app.core.units\n"
                "sys.exit('gi.repository.Gtk' in sys.modules)")
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                              env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)})
        self.assertEqual(done.returncode, 0, done.stderr)

if __name__ == "__main__":
    unittest.main()

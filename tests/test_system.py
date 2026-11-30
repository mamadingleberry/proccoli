"""The real System, exercised only in ways that are safe on any machine."""

import os
import signal
import subprocess
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import helpers  # noqa: E402,F401 (sets sys.path)

from gi.repository import GLib  # noqa: E402

from proccoli.core.system import System  # noqa: E402


def pump(until, timeout=5.0):
    ctx = GLib.MainContext.default()
    end = time.monotonic() + timeout
    while time.monotonic() < end and not until():
        while ctx.pending():
            ctx.iteration(False)
        time.sleep(0.01)
    return until()


class SystemTest(unittest.TestCase):
    def test_run_waits_and_returns_the_output(self):
        rc, out, err = System().run([sys.executable, "-c",
                                     "import sys; print('hi'); print('oops', file=sys.stderr); "
                                     "sys.exit(3)"])
        self.assertEqual((rc, out, err), (3, "hi\n", "oops\n"))
        rc, _out, err = System().run(["/nonexistent/program"])
        self.assertEqual(rc, 127)
        self.assertTrue(err)

    def setUp(self):
        self.s = System()

    def test_which(self):
        self.assertTrue(self.s.which("sh"))
        self.assertIsNone(self.s.which("no-such-program-proccoli"))

    def test_identity(self):
        self.assertEqual(self.s.geteuid(), os.geteuid())
        self.assertEqual(self.s.user_name(0), "root")
        self.assertEqual(self.s.user_name(None), "")
        self.assertEqual(self.s.user_name(4_000_000), "4000000")   # unknown uid
        self.assertGreater(self.s.clk_tck(), 0)
        self.assertEqual(self.s.machine(), os.uname().machine)
        self.assertFalse(self.s.has_file_capabilities("/nonexistent"))

    def test_user_names_are_cached(self):
        self.s.user_name(0)
        self.assertIn(0, self.s._user_names)

    def test_priority_and_affinity_of_own_child(self):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"])
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        self.s.set_priority(child.pid, 7)                  # lowering is always allowed
        self.assertEqual(self.s.get_priority(child.pid), 7)
        cpus = self.s.get_affinity(child.pid)
        one = {min(cpus)}
        self.s.set_affinity(child.pid, one)
        self.assertEqual(self.s.get_affinity(child.pid), one)
        self.s.kill(child.pid, signal.SIGTERM)
        self.assertEqual(child.wait(5), -signal.SIGTERM)

    def test_run_async(self):
        results = []
        self.s.run_async([sys.executable, "-c",
                          "import sys; print('out'); sys.stderr.write('err'); sys.exit(4)"],
                         lambda rc, out, err: results.append((rc, out, err)))
        self.assertTrue(pump(lambda: results))
        self.assertEqual(results, [(4, "out\n", "err")])

    def test_run_async_missing_program(self):
        results = []
        self.s.run_async(["/nonexistent/program"], lambda *r: results.append(r))
        self.assertTrue(pump(lambda: results))
        self.assertEqual(results[0][0], 127)

    def test_stream_reader_factory(self):
        from proccoli.core.runner import StreamReader
        self.assertIsInstance(self.s.stream_reader(), StreamReader)
        self.assertIsNot(self.s.stream_reader(), self.s.stream_reader())

    def test_desktop_app(self):
        self.assertIsNone(self.s.desktop_app("no.such.App.proccoli"))


if __name__ == "__main__":
    unittest.main()


class SystemPartsTest(unittest.TestCase):
    """``System`` is its parts; ``FakeSystem`` stands in for all of them."""

    def public(self, cls):
        return {n for n in dir(cls) if not n.startswith("_") and callable(getattr(cls, n))}

    def own(self, cls):
        return {n for n, v in vars(cls).items() if not n.startswith("_") and callable(v)}

    def test_system_is_made_of_its_parts(self):
        from proccoli.core import system
        parts = (system.Programs, system.Locks, system.ProcessControl,
                 system.ChildProcesses, system.AppLauncher, system.OldExtension,
                 system.Disks)
        self.assertEqual(system.System.__bases__, parts)
        every = set().union(*(self.public(p) for p in parts))
        self.assertEqual(self.public(system.System), every)
        for a in parts:                       # no method written in two parts
            for b in parts:
                if a is not b:
                    self.assertEqual(self.own(a) & self.own(b), set(), (a, b))

    def test_a_part_stands_on_its_own(self):
        from proccoli.core import system
        launcher = system.AppLauncher()       # needs only the session bus part
        self.assertTrue(callable(launcher.bus_name_owned))

    def test_the_fake_has_every_method_tests_can_reach(self):
        from helpers import FakeSystem
        from proccoli.core.system import System
        missing = self.public(System) - self.public(FakeSystem) - {"bus_name_owned"}
        self.assertEqual(missing, set())


class DisksTest(unittest.TestCase):
    def test_free_space_or_none(self):
        import tempfile
        from proccoli.core.system import Disks
        with tempfile.TemporaryDirectory() as tmp:
            self.assertGreater(Disks().free_bytes(tmp), 0)
        self.assertIsNone(Disks().free_bytes("/nonexistent/folder"))


class OldExtensionTest(unittest.TestCase):
    """Window switching is gone: its extension in the person's own folder
    is uninstalled when the window starts."""

    def test_the_window_removes_a_left_over_copy(self):
        import argparse
        from helpers import FakeSystem
        try:
            from proccoli.app import Application
        except (ImportError, ValueError):
            self.skipTest("no GTK")
        from proccoli.core.system import OLD_EXTENSION_UUID
        app = Application(argparse.Namespace(demo=False))
        system = FakeSystem()

        class Ctx:
            pass
        app.ctx = Ctx()
        app.ctx.system = system
        app._remove_old_extension()                   # none there: nothing done
        self.assertFalse(hasattr(system, "removed_extension"))
        system.user_extension = True
        app._remove_old_extension()
        self.assertEqual(system.removed_extension, OLD_EXTENSION_UUID)

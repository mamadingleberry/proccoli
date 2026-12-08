"""The machine recorder's settings file, read without a display."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from helpers import FakeRoot  # noqa: E402

from proccoli.core.machine_config import CONFIG_PATH, DEFAULTS, read_machine_config  # noqa: E402


class MachineConfigTest(unittest.TestCase):
    def read(self, text):
        return read_machine_config(FakeRoot(self, {CONFIG_PATH: text}).sysroot)

    def test_no_file_gives_the_defaults(self):
        self.assertEqual(read_machine_config(FakeRoot(self, {}).sysroot), DEFAULTS)

    def test_values_from_the_file(self):
        config = self.read("[Recorder]\nupdate-interval = 5-seconds\n"
                           "history-max-size = 2048\nhistory-detail-hours = 48\n")
        self.assertEqual(config, {"update-interval": "5-seconds",
                                  "history-max-size": 2048, "history-detail-hours": 48})

    def test_a_missing_key_keeps_its_default(self):
        config = self.read("[Recorder]\nhistory-max-size = 64\n")
        self.assertEqual(config["history-max-size"], 64)
        self.assertEqual(config["update-interval"], DEFAULTS["update-interval"])

    def test_bad_values_are_logged_and_replaced(self):
        with self.assertLogs("proccoli", level="WARNING") as logs:
            config = self.read("[Recorder]\nupdate-interval = sometimes\n"
                               "history-max-size = 99999\nhistory-detail-hours = lots\n")
        self.assertEqual(config, DEFAULTS)
        self.assertEqual(len(logs.records), 3)
        self.assertIn("update-interval", logs.output[0])

    def test_a_broken_file_gives_the_defaults(self):
        with self.assertLogs("proccoli", level="WARNING"):
            self.assertEqual(self.read("update-interval = 5-seconds\n"), DEFAULTS)


if __name__ == "__main__":
    unittest.main()


class MachineSettingsTest(unittest.TestCase):
    """The machine recorder's settings: the file's, fixed (``--system``)."""

    def settings(self, text=None):
        from proccoli import metrics
        from proccoli.core.settings import Settings
        files = {CONFIG_PATH: text} if text is not None else {}
        return metrics.machine_settings(FakeRoot(self, files).sysroot, Settings.for_tests())

    def test_the_files_values_are_pinned(self):
        from mamadingleberry_app.core.settings import is_pinned
        from proccoli.core.profile import fixed_by_machine
        s = self.settings("[Recorder]\nupdate-interval = 5-seconds\nhistory-max-size = 64\n")
        self.assertEqual(s.get("update-interval"), "5-seconds")
        self.assertEqual(s.get("history-max-size"), 64)
        self.assertEqual(s.get("history-detail-hours"), DEFAULTS["history-detail-hours"])
        s.set("update-interval", "1-second")                  # nobody can change them here
        self.assertEqual(s.get("update-interval"), "5-seconds")
        for key in ("update-interval", "history-max-size", "history-detail-hours", "history"):
            self.assertTrue(is_pinned(s, key), key)
            self.assertTrue(fixed_by_machine(s, key), key)
        self.assertFalse(is_pinned(s, "base"))

    def test_history_is_always_on(self):
        s = self.settings()
        s.set("history", False)
        self.assertTrue(s.get("history"))

    def test_a_recorder_profile(self):
        s = self.settings()
        self.assertFalse(s.profile.gpu_elevate)              # never asks for a password
        self.assertEqual(s.profile.name, "metrics")

    def test_the_system_flag(self):
        from proccoli import metrics
        self.assertTrue(metrics.parse_args(["--system"]).system)
        self.assertFalse(metrics.parse_args([]).system)

    def test_the_machine_context_reads_no_processes(self):
        # Other people's command lines are never read: the recorder keeps
        # no process list at all, only each device's readings.
        from dataclasses import fields
        from proccoli.context import MetricsContext
        self.assertNotIn("processes", {f.name for f in fields(MetricsContext)})


class MachinePathsTest(unittest.TestCase):
    def test_systemds_state_directory_first(self):
        from pathlib import Path
        from proccoli.core.machine_config import machine_history_path
        self.assertEqual(machine_history_path({}), Path("/var/lib/proccoli/history.sqlite3"))
        self.assertEqual(machine_history_path({"STATE_DIRECTORY": "/srv/p:/other"}),
                         Path("/srv/p/history.sqlite3"))


class ChooseRecorderTest(unittest.TestCase):
    """Which recorder a window follows."""

    def test_the_machines_when_it_serves_and_its_history_is_readable(self):
        from pathlib import Path
        from proccoli.core.machine_config import RecorderChoice, choose_recorder
        own, machine = Path("/home/a/h.sqlite3"), Path("/var/lib/proccoli/history.sqlite3")
        self.assertEqual(choose_recorder(True, True, own, machine),
                         RecorderChoice(True, machine, own))
        for serves, readable in ((True, False), (False, True), (False, False)):
            with self.subTest(serves=serves, readable=readable):
                # Not in the proccoli group, or no machine recorder: their own.
                self.assertEqual(choose_recorder(serves, readable, own, machine),
                                 RecorderChoice(False, own))

    def test_a_window_with_its_own_context_never_asks_the_system_bus(self):
        import argparse
        try:
            from proccoli.app import Application
        except (ImportError, ValueError):
            self.skipTest("no GTK")
        app = Application(argparse.Namespace(demo=False), context_factory=lambda *a: None)
        from pathlib import Path
        self.assertFalse(app._recorder(Path("/x")).machine)
        app = Application(argparse.Namespace(demo=False),
                          choose_recorder=lambda own: "chosen")
        self.assertEqual(app._recorder(Path("/x")), "chosen")


class FindRecorderTest(unittest.TestCase):
    """The window, ``--watch`` and the browser view follow the same
    recorder, chosen by one rule."""

    def setUp(self):
        import tempfile
        from pathlib import Path
        from helpers import FakeSystem
        from proccoli.metrics_bus import BUS_NAME
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.own = Path(tmp.name, "own.sqlite3")
        self.machine = Path(tmp.name, "machine.sqlite3")
        self.machine.write_bytes(b"")
        self.system = FakeSystem()
        self.system.system_names.add(BUS_NAME)          # the machine recorder serves
        self.bus_name = BUS_NAME

    def find(self):
        from proccoli.metrics_bus import find_recorder
        return find_recorder(self.system, self.own, self.machine)

    def test_a_member_follows_the_machines(self):
        from proccoli.core.machine_config import RecorderChoice
        self.assertEqual(self.find(), RecorderChoice(True, self.machine, self.own))

    def test_even_while_their_own_runs_too(self):
        self.system.session_names.add(self.bus_name)
        self.assertTrue(self.find().machine)

    def test_anyone_else_follows_their_own(self):
        from proccoli.core.machine_config import RecorderChoice
        self.system.unreadable.add(str(self.machine))   # not in the proccoli group
        self.assertEqual(self.find(), RecorderChoice(False, self.own))

    def test_without_the_machine_recorder_everyone_follows_their_own(self):
        self.system.system_names.clear()
        self.assertFalse(self.find().machine)

    def test_the_programs_use_this_persons_and_the_machines_files(self):
        from pathlib import Path
        from proccoli.metrics_bus import default_recorder
        env = {"XDG_STATE_HOME": str(self.own.parent), "STATE_DIRECTORY": str(self.machine.parent)}
        self.machine.rename(self.machine.with_name("history.sqlite3"))
        choice = default_recorder(self.system, env)
        self.assertEqual((choice.machine, choice.history, choice.earlier),
                         (True, self.machine.with_name("history.sqlite3"),
                          Path(self.own.parent, "proccoli", "history.sqlite3")))

    def test_the_browser_view_reads_the_history_of_the_recorder_it_follows(self):
        from proccoli.core.history_db import HistoryDb
        from proccoli.web.run import history_opener
        machine_choice = self.find()
        HistoryDb(machine_choice.history).close()          # the machine's history, written
        db = history_opener(machine_choice)()
        self.addCleanup(db.close)
        self.assertEqual(db.path, self.machine)
        self.system.unreadable.add(str(self.machine))
        self.assertIsNone(history_opener(self.find())())  # their own, not written yet


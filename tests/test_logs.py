"""Proccoli's logs on the shared library's logging: where each program's
file is, which logger it writes, and the settings it reads."""

import logging
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli import COLLECTOR, WINDOW  # noqa: E402
from proccoli.core import logs  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402


class PathTest(unittest.TestCase):
    def test_the_window_logs_where_it_always_has(self):
        self.assertEqual(logs.log_path(env={"XDG_STATE_HOME": "/s"}),
                         Path("/s/proccoli/proccoli-gui.log"))
        self.assertEqual(logs.log_path(env={}, home=Path("/h")),
                         Path("/h/.local/state/proccoli/proccoli-gui.log"))

    def test_the_recorder_logs_beside_it(self):
        env = {"XDG_STATE_HOME": "/s"}
        self.assertEqual(logs.log_path(COLLECTOR, env=env), Path("/s/proccoli/proccoli.log"))
        self.assertEqual(logs.log_path(WINDOW, env=env), logs.log_path(env=env))


class LoggerTest(unittest.TestCase):
    def test_every_module_logger_is_under_the_apps(self):
        """Modules log on ``logging.getLogger(__name__)``, so the file log on
        ``proccoli`` takes them all, and GTK's own warnings stay out."""
        self.assertEqual(logs.logger().name, "proccoli")
        self.assertEqual(logs.logger("performance").name, "proccoli.performance")
        ancestors, node = [], logging.getLogger("proccoli.devices.cpu").parent
        while node is not None:
            ancestors.append(node)
            node = node.parent
        self.assertIn(logs.logger(), ancestors)


class SettingsTest(unittest.TestCase):
    def test_the_schema_has_the_keys_the_library_reads(self):
        keys = Settings.for_tests().spec.keys
        for key in logs.SETTINGS_KEYS:
            self.assertIn(key, keys)


class RuntimeTest(unittest.TestCase):
    def test_a_line_reads_as_before(self):
        """The window's runtime writes Proccoli's lines in the same form:
        an ISO time in UTC, the level, the module's logger, the message."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "proccoli-gui.log"
        settings = Settings.for_tests({"log-level": "info"})
        quiet = types.SimpleNamespace(start=lambda: None, stop=lambda: None)
        runtime = logs.runtime(settings, path, watchdog_factory=lambda _logger: quiet,
                               system_module=types.SimpleNamespace(excepthook=None)).start()
        try:
            logging.getLogger("proccoli.devices.cpu").info("read %d cores", 8)
        finally:
            runtime.shutdown()
        line = path.read_text().splitlines()[-1]
        self.assertRegex(line, r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z INFO "
                               r"proccoli\.devices\.cpu: read 8 cores$")


if __name__ == "__main__":
    unittest.main()

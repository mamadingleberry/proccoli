"""Hardening: what other people, devices and tools can feed Proccoli is
kept in bounds (control characters, an untrusted history file, callers
of the machine's recorder), and its packages can be checked."""

import logging
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from mamadingleberry_app.core.textsafe import printable, single_line  # noqa: E402


class PrintableTest(unittest.TestCase):
    """Text from devices and tools reaches terminals and log files."""

    def test_control_characters_become_visible(self):
        self.assertEqual(printable("disk\x1b[2J\x07"), "disk\\x1b[2J\\x07")
        self.assertEqual(printable("a\x9bb"), "a\\x9bb")          # a C1 control (CSI)
        self.assertEqual(printable("a\x7fb"), "a\\x7fb")

    def test_ordinary_text_is_untouched(self):
        for text in ("Résumé ✓ 42 °C", "↓ 1.2 MB/s · ↑ 30 kB/s", "line one\nline two\tok"):
            self.assertEqual(printable(text), text)

    def test_one_line_for_plain_output(self):
        self.assertEqual(single_line("a\nfake: line\r\tb"), "a fake: line  b")
        self.assertEqual(single_line("x\x1b]0;title\x07"), "x\\x1b]0;title\\x07")


class LogFormatTest(unittest.TestCase):
    def test_the_log_never_writes_control_characters(self):
        from mamadingleberry_app.core.applog import UtcFormatter
        record = logging.LogRecord("proccoli", logging.INFO, __file__, 1,
                                   "drive %s added", ("Evil\x1b[31mRed",), None)
        line = UtcFormatter().format(record)
        self.assertNotIn("\x1b", line)
        self.assertIn("Evil\\x1b[31mRed", line)


class PlainWatchTest(unittest.TestCase):
    def test_plain_lines_are_single_and_printable(self):
        from proccoli.watch import client
        printed = []
        client.emit_line(printed.append, "2 devices: a\x1b[2J, b\nfake")
        self.assertEqual(printed, ["2 devices: a\\x1b[2J, b fake"])


class TrustedSchemaTest(unittest.TestCase):
    """A history someone else wrote (the machine's) is read with SQLite's
    defenses for untrusted files."""

    def test_every_connection_distrusts_the_schema(self):
        from pathlib import Path
        from proccoli.core.history_db import HistoryDb
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "h" / "history.sqlite3"
            writer = HistoryDb(path)
            reader = HistoryDb(path, readonly=True)
            for db in (writer, reader):
                self.assertEqual(db.conn.execute("PRAGMA trusted_schema").fetchone()[0], 0)
            reader.close()
            writer.close()


class MachineCallerLimitsTest(unittest.TestCase):
    """On the system bus, callers are other people: limits for each."""

    def test_retry_once_per_interval_per_caller(self):
        from proccoli.metrics_service import CallLimiter
        clock = [100.0]
        limiter = CallLimiter(interval_s=10.0, clock=lambda: clock[0])
        self.assertTrue(limiter.allow(":1.5"))
        self.assertFalse(limiter.allow(":1.5"))
        self.assertTrue(limiter.allow(":1.6"))                 # another caller
        clock[0] += 10.0
        self.assertTrue(limiter.allow(":1.5"))

    def test_subscribers_are_capped(self):
        from proccoli.metrics_service import MAX_SUBSCRIBERS
        self.assertGreaterEqual(MAX_SUBSCRIBERS, 16)
        self.assertLessEqual(MAX_SUBSCRIBERS, 256)


if __name__ == "__main__":
    unittest.main()

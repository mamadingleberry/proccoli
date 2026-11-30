"""Exporting any part of the saved history: the five ranges, each level
in its own file with no time twice, the sessions, the estimate, the
database copy, and cancelling."""

import csv
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli.core.history_db import DAY_MS, HOUR_MS, MINUTE_MS, HistoryDb  # noqa: E402
from proccoli.core.history_export import (ExportCancelled, ExportScope, estimate,  # noqa: E402
                                          export_range, scope_range)

NOW = 1_795_470_000_000 - 1_795_470_000_000 % HOUR_MS     # on the hour
WEEK_MS = 7 * DAY_MS


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def times(rows):
    return [r[0] for r in rows[1:]]


class RangeCase(unittest.TestCase):
    """Eight days of a reading a minute, kept as the recorder keeps it:
    every reading for the last 2 hours, minutes for the last day, hours
    before that."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.path = self.dir / "history.sqlite3"
        db = HistoryDb(self.path)
        tbl = db.ensure_device("cpu", "Processor", "cpu")
        col, _scale = db.ensure_columns(tbl, {"usage": "%"})["usage"]
        with db.transaction():
            db.start_session(NOW - 8 * DAY_MS, "1.0")
            db.end_session(NOW - 8 * DAY_MS, NOW - 3 * DAY_MS)
            db.start_session(NOW - 2 * DAY_MS, "1.0")
            db.end_session(NOW - 2 * DAY_MS, NOW)
            for t in range(NOW - 8 * DAY_MS, NOW, MINUTE_MS):
                db.insert(tbl, t, {col: 2500})
            db.roll_up(NOW)
            db.expire(NOW, 2 * HOUR_MS, DAY_MS)
        db.close()
        self.out = self.dir / "out"
        self.out.mkdir()

    def export(self, scope, **kwargs):
        start, end = scope_range(scope, NOW, NOW - 2 * DAY_MS, self.oldest())
        return export_range(self.path, self.out, start, end, scope=scope, now_s=NOW / 1000,
                            **kwargs)

    def oldest(self):
        db = HistoryDb(self.path, readonly=True)
        try:
            return db.oldest_any()
        finally:
            db.close()


class ScopeRangeTest(unittest.TestCase):
    def test_each_scope_ends_now(self):
        session, oldest = NOW - 2 * DAY_MS, NOW - 8 * DAY_MS
        self.assertEqual(scope_range(ExportScope.SESSION, NOW, session, oldest), (session, NOW))
        self.assertEqual(scope_range(ExportScope.HOUR, NOW, session, oldest),
                         (NOW - HOUR_MS, NOW))
        self.assertEqual(scope_range(ExportScope.DAY, NOW, session, oldest), (NOW - DAY_MS, NOW))
        self.assertEqual(scope_range(ExportScope.WEEK, NOW, session, oldest),
                         (NOW - WEEK_MS, NOW))
        self.assertEqual(scope_range(ExportScope.ALL, NOW, session, oldest), (oldest, NOW))

    def test_nothing_saved_is_no_range(self):
        self.assertIsNone(scope_range(ExportScope.ALL, NOW, None, None))
        self.assertIsNone(scope_range(ExportScope.SESSION, NOW, None, None))


class ExportRangeTest(RangeCase):
    def test_all_saved_history_has_each_level_once(self):
        result = self.export(ExportScope.ALL)
        self.assertEqual(result.files[:3], ["cpu-hours.csv", "cpu-minutes.csv", "cpu.csv"])
        hours = read_rows(result.folder / "cpu-hours.csv")
        minutes = read_rows(result.folder / "cpu-minutes.csv")
        detail = read_rows(result.folder / "cpu.csv")
        self.assertEqual(hours[0], ["time_utc", "usage_percent_avg", "usage_percent_min",
                                    "usage_percent_max"])
        self.assertEqual(hours[1][1:], ["25", "25", "25"])
        # Each level picks up where the coarser one stops: no time twice.
        self.assertLess(times(hours)[-1], times(minutes)[0])
        self.assertLess(times(minutes)[-1], times(detail)[0])
        self.assertEqual(len(detail) - 1, 120)                    # two hours of minutes
        manifest = json.loads((result.folder / "export.json").read_text())
        self.assertEqual(manifest["scope"], "all")
        self.assertEqual([f["level"] for f in manifest["files"]], ["hours", "minutes", "detail"])
        self.assertEqual(len(manifest["sessions"]), 2)            # gaps can be told apart
        self.assertNotIn("session", manifest)

    def test_the_last_hour_is_detail_only(self):
        result = self.export(ExportScope.HOUR)
        self.assertEqual(result.files[0], "cpu.csv")
        self.assertEqual(len(read_rows(result.folder / "cpu.csv")) - 1, 60)
        manifest = json.loads((result.folder / "export.json").read_text())
        self.assertEqual(manifest["range"]["start_utc"][:16], "2026-11-23T20:00")
        self.assertEqual(len(manifest["sessions"]), 1)

    def test_the_database_itself_when_asked(self):
        result = self.export(ExportScope.ALL, include_database=True)
        self.assertIn("history.sqlite3", result.files)
        copy = sqlite3.connect(result.folder / "history.sqlite3")
        self.addCleanup(copy.close)
        self.assertGreater(copy.execute('SELECT count(*) FROM "d_cpu_h"').fetchone()[0], 100)
        self.assertNotIn("history.sqlite3", self.export(ExportScope.ALL).files)

    def test_the_database_copy_is_readable_only_by_you(self):
        # Like every other exported file, whatever the umask: a copy
        # moved out of the private export folder stays private.
        old = os.umask(0o022)
        self.addCleanup(os.umask, old)
        result = self.export(ExportScope.ALL, include_database=True)
        mode = (result.folder / "history.sqlite3").stat().st_mode & 0o777
        self.assertEqual(mode, 0o600)

    def test_cancelling_removes_the_folder(self):
        cancel = threading.Event()
        cancel.set()
        with self.assertRaises(ExportCancelled):
            self.export(ExportScope.ALL, cancel=cancel)
        self.assertEqual(list(self.out.iterdir()), [])


class EstimateTest(RangeCase):
    def test_rows_and_size_per_range(self):
        hour = estimate(self.path, *scope_range(ExportScope.HOUR, NOW, None, None))
        self.assertEqual(hour.rows, 60)
        everything = estimate(self.path, self.oldest(), NOW)
        self.assertEqual(everything.rows, 7 * 24 + 22 * 60 + 120)    # hours, minutes, detail
        self.assertGreater(everything.bytes, hour.bytes)
        self.assertEqual(everything.sessions, 2)
        with_db = estimate(self.path, self.oldest(), NOW, include_database=True)
        self.assertEqual(with_db.bytes - everything.bytes, os.path.getsize(self.path))


if __name__ == "__main__":
    unittest.main()

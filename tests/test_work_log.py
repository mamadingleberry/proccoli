"""This repository's work log is well formed, and has a row for every
Feature and Bug. The script that writes it, ``work_log.py``, and its own
tests are in the software-engineering plugin (``tests/skill_scripts.py``
finds it); without the plugin these tests are skipped."""

from __future__ import annotations

import csv
import glob
import importlib.util
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "docs", "work-log.csv")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from skill_scripts import scripts_dir  # noqa: E402

SCRIPTS = scripts_dir()
work_log = None
if SCRIPTS is not None:
    _spec = importlib.util.spec_from_file_location("work_log", os.path.join(SCRIPTS, "work_log.py"))
    work_log = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(work_log)


@unittest.skipIf(work_log is None, "the software-engineering plugin isn't installed")
class RepositoryLogTest(unittest.TestCase):
    def test_the_repository_log_is_well_formed(self):
        with open(LOG, encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(work_log.problems(work_log.load(LOG), text), [])

    def test_every_feature_and_bug_has_a_row(self):
        rows = {(r["Kind"], r["No"]): r for r in work_log.load(LOG)}
        for kind in ("feature", "bug"):
            for path in glob.glob(os.path.join(ROOT, "docs", "plan", f"{kind}s", "*.md")):
                no = str(int(re.search(r"-(\d+)-", os.path.basename(path)).group(1)))
                row = rows.get((kind.capitalize(), no))
                self.assertIsNotNone(row, path)
                self.assertTrue(os.path.exists(os.path.join(ROOT, "docs", row["Plan"])), path)
                if row["Design"]:
                    self.assertTrue(os.path.exists(os.path.join(ROOT, "docs", row["Design"])))

    def test_the_header_is_the_scripts(self):
        with open(LOG, encoding="utf-8", newline="") as f:
            self.assertEqual(next(csv.reader(f)), work_log.COLUMNS)


if __name__ == "__main__":
    unittest.main()

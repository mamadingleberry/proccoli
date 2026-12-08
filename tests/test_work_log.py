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
                plan, design = work_log.doc_links(ROOT, row["Kind"], int(no))
                self.assertTrue(plan and os.path.exists(os.path.join(ROOT, "docs", plan)), path)
                if design:
                    self.assertTrue(os.path.exists(os.path.join(ROOT, "docs", design)))

    def test_each_row_agrees_with_its_plan_files_status(self):
        """A row's status and release say what its plan file's status line
        says, so built work isn't offered as work still to do. The log no
        longer names the plan file; it's found from the item's kind and number."""
        for row in work_log.load(LOG):
            if not row["No"]:
                continue
            plan, _design = work_log.doc_links(ROOT, row["Kind"], int(row["No"]))
            if not plan:
                continue
            with open(os.path.join(ROOT, "docs", plan), encoding="utf-8") as f:
                status = next((line for line in f
                               if line.startswith("*") and not line.startswith("**")), "")
            with self.subTest(item=f"{row['Kind']} {row['No']}", plan=status.strip()[:40]):
                if re.match(r"\*(✅ Built|✅ Fixed|✅ Answered|✅ Done|Fixed|Done)", status):
                    self.assertEqual(row["Status"], "done")
                    release = re.search(r"v\d+\.\d+\.\d+|Unreleased", status)
                    self.assertEqual(row["Release"], release.group(0) if release else row["Release"])
                elif re.match(r"\*(✖ )?(Cancelled|Dropped)", status):
                    self.assertEqual(row["Status"], "cancelled")
                else:
                    self.assertNotIn(row["Status"], ("done", "cancelled"))

    def test_the_header_is_the_scripts(self):
        with open(LOG, encoding="utf-8", newline="") as f:
            self.assertEqual(next(csv.reader(f)), work_log.COLUMNS)


if __name__ == "__main__":
    unittest.main()

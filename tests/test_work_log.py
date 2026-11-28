"""The work log: a row per feature and bug, written only by its script."""

from __future__ import annotations

import csv
import glob
import importlib.util
import os
import re
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, ".claude", "skills", "software-project", "scripts")
LOG = os.path.join(ROOT, "docs", "work-log.csv")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


work_log = _load("work_log")
TOTALS = {"minutes": 4.5, "calls": 6, "output_tokens": 1000, "input_tokens": 10,
          "cache_creation_input_tokens": 990, "cache_read_input_tokens": 50000,
          "cost_usd": 0.04, "models": ["claude-opus-5-5"]}


class WorkLogTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(self.root))
        for side in ("plan", "design"):
            os.makedirs(os.path.join(self.root, "docs", side, "features"))
            open(os.path.join(self.root, "docs", side, "features",
                              "feature-07-export.md"), "w").close()

    def test_a_new_row_finds_its_files(self):
        rows = []
        row = work_log.add(rows, "feature", 7, "Export", root=self.root,
                           logged="2026-11-28T10:00:00Z")
        self.assertEqual((row["Kind"], row["No"], row["Status"], row["Plan"], row["Design"]),
                         ("Feature", "7", "open", "plan/features/feature-07-export.md",
                          "design/features/feature-07-export.md"))

    def test_waiting_work_gets_its_number_later(self):
        rows = []
        work_log.add(rows, "bug", None, "Leaks", status="needs-input")
        work_log.add(rows, "bug", 9, "Leaks", root=self.root)
        self.assertEqual([(r["No"], r["Status"]) for r in rows], [("9", "open")])

    def test_done_adds_up_the_stages(self):
        rows = []
        work_log.add(rows, "feature", 7, "Export", root=self.root)
        work_log.complete(rows, "feature", 7, TOTALS, "Easy", completed="2026-11-28T11:00:00Z")
        row = work_log.complete(rows, "feature", 7, TOTALS, "Moderate")
        self.assertEqual((row["Status"], row["Minutes"], row["Model Calls"],
                          row["New Input Tokens"], row["Cost (USD, API estimate)"],
                          row["Complexity"], row["Release"], row["Models"]),
                         ("done", "9", "12", "2000", "0.08", "Moderate", "Unreleased",
                          "claude-opus-5-5"))

    def test_only_the_scale_is_accepted(self):
        rows = []
        work_log.add(rows, "feature", 7, "Export", root=self.root)
        with self.assertRaises(ValueError):
            work_log.complete(rows, "feature", 7, TOTALS, "Trivial")
        with self.assertRaises(ValueError):
            work_log.add(rows, "idea", 1, "x")

    def test_problems_are_found(self):
        rows = [{"Kind": "Feature", "No": "7", "Title": "A", "Status": "done"},
                {"Kind": "Feature", "No": "7", "Title": "B", "Status": "open",
                 "Logged (UTC)": "yesterday"},
                {"Kind": "Bug", "No": "", "Title": "C", "Status": "open",
                 "Minutes": "lots"}]
        found = "\n".join(work_log.problems(rows))
        for text in ("no Completed date", "twice", "Logged (UTC) 'yesterday'",
                     "has no number", "Minutes 'lots'"):
            self.assertIn(text, found)

    def test_the_file_round_trips(self):
        rows = []
        work_log.add(rows, "bug", 3, 'Named "python3", oddly', root=self.root)
        work_log.add(rows, "feature", 7, "Export, all of it", root=self.root)
        path = os.path.join(self.root, "log.csv")
        work_log.save(path, rows)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        loaded = work_log.load(path)
        self.assertEqual(work_log.problems(loaded, text), [])
        self.assertEqual([r["Kind"] for r in loaded], ["Feature", "Bug"])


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

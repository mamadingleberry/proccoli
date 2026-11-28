#!/usr/bin/env python3
"""The work log: one CSV row per Feature and Bug, from logged to done.

``docs/work-log.csv`` holds what each piece of work was, when it was asked
for and finished, how hard it was, and what it cost (time, model calls,
tokens, and dollars at the Claude API's list prices). A row is added when
the work is logged (even before it has a number, while it waits for the
user's input) and filled in when it's done; work done in stages adds up.

    work_log.py add  --kind feature --no 40 --title "..."      # a new Feature or Bug
    work_log.py add  --kind bug --title "..." --status needs-input
    work_log.py done --kind feature --no 40 --since 2026-11-28T18:42:23Z \\
                     --complexity Moderate [--release Unreleased]
    work_log.py set  --kind bug --no 26 --status in-progress   # any other column
    work_log.py check                                            # the file is well-formed

CSV, so it diffs line by line, GitHub shows it as a table, and a
spreadsheet opens it; it holds nothing private (no names, paths outside
the repository, or prompts).
"""

from __future__ import annotations

import argparse
import csv
import glob
import io
import os
import re
import sys
from datetime import datetime, timezone
from typing import Optional

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join("docs", "work-log.csv")

COLUMNS = ["Kind", "No", "Title", "Status", "Logged (UTC)", "Completed (UTC)", "Release",
           "Complexity", "Steps", "Minutes", "Model Calls", "Output Tokens",
           "New Input Tokens", "Cached Input Tokens", "Cost (USD, API estimate)", "Models",
           "Plan", "Design", "Notes"]
KINDS = ("Feature", "Bug")
STATUSES = ("needs-input", "open", "in-progress", "done")
# How hard the work was, judged when it's done: from a one-line change to
# work spread over several releases.
COMPLEXITY = ("Very Easy", "Easy", "Moderate", "Complex", "Very Complex", "Astronomical")
NUMBERS = ("Minutes", "Model Calls", "Output Tokens", "New Input Tokens",
           "Cached Input Tokens", "Cost (USD, API estimate)")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)?$")


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def dumps(rows: list[dict]) -> str:
    """The file's text: features then bugs, by number; unnumbered ones last."""
    def key(r):
        no = r.get("No") or ""
        return (KINDS.index(r["Kind"]) if r["Kind"] in KINDS else 9,
                not no.isdigit(), int(no) if no.isdigit() else 0, r.get("Title", ""))
    out = io.StringIO()
    writer = csv.DictWriter(out, COLUMNS, lineterminator="\n")
    writer.writeheader()
    for row in sorted(rows, key=key):
        writer.writerow({c: row.get(c, "") for c in COLUMNS})
    return out.getvalue()


def save(path: str, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(dumps(rows))


def kind_name(kind: str) -> str:
    name = kind.strip().capitalize()
    if name not in KINDS:
        raise ValueError(f"kind must be feature or bug, not {kind!r}")
    return name


def find(rows: list[dict], kind: str, no: Optional[int], title: Optional[str] = None):
    kind = kind_name(kind)
    for row in rows:
        if row["Kind"] != kind:
            continue
        if no is not None and row["No"] == str(no):
            return row
        if no is None and title and row["Title"] == title:
            return row
    return None


def doc_links(root: str, kind: str, no: int) -> tuple[str, str]:
    """The plan and design files' paths, relative to ``docs/``, if they exist."""
    kind = kind_name(kind).lower()
    found = []
    for side in ("plan", "design"):
        hits = sorted(glob.glob(os.path.join(root, "docs", side, f"{kind}s",
                                              f"{kind}-{no:02d}-*.md")))
        found.append(os.path.relpath(hits[0], os.path.join(root, "docs")) if hits else "")
    return found[0], found[1]


def add(rows: list[dict], kind: str, no: Optional[int], title: str, *,
        status: str = "open", logged: Optional[str] = None, root: str = ".") -> dict:
    """A new row, or the waiting one (same title, no number yet) given its number."""
    if status not in STATUSES:
        raise ValueError(f"status must be one of {', '.join(STATUSES)}")
    row = find(rows, kind, no) if no is not None else None
    if row is None and no is not None:
        row = next((r for r in rows if r["Kind"] == kind_name(kind) and not r["No"]
                    and r["Title"] == title), None)
    if row is None:
        row = {c: "" for c in COLUMNS}
        row.update({"Kind": kind_name(kind), "Logged (UTC)": logged or now_utc()})
        rows.append(row)
    row.update({"Title": title, "Status": status})
    if no is not None:
        row["No"] = str(no)
        row["Plan"], row["Design"] = doc_links(root, kind, no)
    return row


def _plus(old: str, new: float) -> str:
    value = (float(old) if old else 0.0) + new
    return f"{value:.2f}" if not value.is_integer() else str(int(value))


def complete(rows: list[dict], kind: str, no: int, totals: dict, complexity: str, *,
             release: str = "Unreleased", completed: Optional[str] = None,
             steps: Optional[int] = None) -> dict:
    """Mark the work done and add what it cost (``usage.usage()`` totals)."""
    if complexity not in COMPLEXITY:
        raise ValueError(f"complexity must be one of {', '.join(COMPLEXITY)}")
    row = find(rows, kind, no)
    if row is None:
        raise KeyError(f"no row for {kind} {no}: add it first")
    for column, value in (("Minutes", totals["minutes"]), ("Model Calls", totals["calls"]),
                          ("Output Tokens", totals["output_tokens"]),
                          ("New Input Tokens", totals["input_tokens"]
                           + totals["cache_creation_input_tokens"]),
                          ("Cached Input Tokens", totals["cache_read_input_tokens"]),
                          ("Cost (USD, API estimate)", totals.get("cost_usd", 0.0))):
        old = row[column] if re.fullmatch(r"[\d.]+", row[column] or "") else ""
        row[column] = _plus(old, float(value))
    row["Cost (USD, API estimate)"] = f"{float(row['Cost (USD, API estimate)']):.2f}"
    models = set(filter(None, row["Models"].split(" "))) | set(totals.get("models", []))
    row.update({"Status": "done", "Completed (UTC)": completed or now_utc(),
                "Release": release, "Complexity": complexity,
                "Models": " ".join(sorted(models))})
    if steps is not None:
        row["Steps"] = str(steps)
    return row


def problems(rows: list[dict], text: Optional[str] = None) -> list[str]:
    """What's wrong with the log: bad values, duplicates, or a file not in its order."""
    found, seen = [], set()
    for n, row in enumerate(rows, 2):
        where = f"line {n}"
        if row.get("Kind") not in KINDS:
            found.append(f"{where}: Kind {row.get('Kind')!r}")
        if row.get("Status") not in STATUSES:
            found.append(f"{where}: Status {row.get('Status')!r}")
        no = row.get("No") or ""
        if no:
            if not no.isdigit():
                found.append(f"{where}: No {no!r}")
            if (row["Kind"], no) in seen:
                found.append(f"{where}: {row['Kind']} {no} twice")
            seen.add((row["Kind"], no))
        elif row.get("Status") != "needs-input":
            found.append(f"{where}: only work waiting for input has no number")
        if not row.get("Title"):
            found.append(f"{where}: no Title")
        for column in ("Logged (UTC)", "Completed (UTC)"):
            if row.get(column) and not DATE.match(row[column]):
                found.append(f"{where}: {column} {row[column]!r}")
        if row.get("Status") == "done" and not row.get("Completed (UTC)"):
            found.append(f"{where}: done but no Completed date")
        if row.get("Complexity") and row["Complexity"] not in COMPLEXITY:
            found.append(f"{where}: Complexity {row['Complexity']!r}")
        for column in NUMBERS:
            value = row.get(column) or ""
            if value and not re.fullmatch(r"\d+(\.\d+)?", value):
                found.append(f"{where}: {column} {value!r}")
    if text is not None and text != dumps(rows):
        found.append("not in the order and format work_log.py writes")
    return found


def _usage_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("usage", os.path.join(HERE, "usage.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", default=DEFAULT_PATH)
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add", help="log a new Feature or Bug")
    a.add_argument("--kind", required=True)
    a.add_argument("--no", type=int)
    a.add_argument("--title", required=True)
    a.add_argument("--status", default="open", choices=STATUSES)
    d = sub.add_parser("done", help="mark it done and add this session's cost")
    d.add_argument("--kind", required=True)
    d.add_argument("--no", type=int, required=True)
    d.add_argument("--since", required=True, help="UTC start of the work")
    d.add_argument("--until", help="UTC end (default: now)")
    d.add_argument("--complexity", required=True, choices=COMPLEXITY)
    d.add_argument("--release", default="Unreleased")
    d.add_argument("--steps", type=int)
    d.add_argument("--transcript")
    s = sub.add_parser("set", help="change one column")
    s.add_argument("--kind", required=True)
    s.add_argument("--no", type=int, required=True)
    s.add_argument("--status", choices=STATUSES)
    s.add_argument("--release")
    s.add_argument("--notes")
    sub.add_parser("check", help="say what's wrong with the file")
    args = parser.parse_args(argv)

    rows = load(args.file)
    if args.command == "check":
        with open(args.file, encoding="utf-8") as f:
            found = problems(rows, f.read())
        print("\n".join(found) or "OK")
        return 1 if found else 0
    if args.command == "add":
        row = add(rows, args.kind, args.no, args.title, status=args.status)
    elif args.command == "done":
        usage = _usage_module()
        path = args.transcript or usage.transcript_for(os.getcwd())
        if not path:
            print("no transcript found for this folder", file=sys.stderr)
            return 1
        until = usage.parse_time(args.until) if args.until else datetime.now(timezone.utc)
        with open(path, encoding="utf-8") as f:
            totals = usage.usage(f, usage.parse_time(args.since), until)
        row = complete(rows, args.kind, args.no, totals, args.complexity,
                       release=args.release, steps=args.steps)
        print(usage.report(totals))
    else:
        row = find(rows, args.kind, args.no)
        if row is None:
            print(f"no row for {args.kind} {args.no}", file=sys.stderr)
            return 1
        for column, value in (("Status", args.status), ("Release", args.release),
                              ("Notes", args.notes)):
            if value is not None:
                row[column] = value
    save(args.file, rows)
    print(",".join(row.get(c, "") for c in ("Kind", "No", "Title", "Status")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

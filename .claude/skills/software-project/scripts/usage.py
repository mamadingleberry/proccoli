#!/usr/bin/env python3
"""Time and tokens spent in this Claude Code session since a moment.

Claude Code writes each session's transcript to
``~/.claude/projects/<working folder, / as ->/<session id>.jsonl``; every
model call there carries its ``usage`` and a UTC ``timestamp``. This sums
the calls between ``--since`` and ``--until`` (default: now), counting a
message once (its usage repeats on each of its content blocks).

    date -u +%Y-%m-%dT%H:%M:%SZ              # at the start of a feature
    python3 .claude/skills/software-project/scripts/usage.py --since 2026-11-28T08:00:00Z
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timezone
from typing import Iterable, Optional

FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
          "output_tokens")


def parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)


def transcript_for(cwd: str, home: str = os.path.expanduser("~")) -> Optional[str]:
    """The newest transcript of the session working in ``cwd``."""
    folder = os.path.join(home, ".claude", "projects", cwd.replace("/", "-"))
    files = glob.glob(os.path.join(folder, "*.jsonl"))
    return max(files, key=os.path.getmtime) if files else None


def usage(lines: Iterable[str], since: datetime, until: datetime) -> dict:
    """Totals per field, the number of model calls, and the span covered."""
    calls: dict[str, dict] = {}
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        message = entry.get("message")
        if not isinstance(message, dict) or not message.get("usage") or "timestamp" not in entry:
            continue
        when = parse_time(entry["timestamp"])
        if since <= when <= until:
            calls[message.get("id") or entry.get("uuid")] = message["usage"]
    totals = {f: sum(int(u.get(f) or 0) for u in calls.values()) for f in FIELDS}
    totals["calls"] = len(calls)
    totals["minutes"] = round((until - since).total_seconds() / 60, 1)
    return totals


def report(t: dict) -> str:
    """One line for a response's summary."""
    fresh = t["input_tokens"] + t["cache_creation_input_tokens"]
    return (f"{t['minutes']:g} min; {t['calls']} model calls; "
            f"{t['output_tokens']:,} output tokens, {fresh:,} new input tokens, "
            f"{t['cache_read_input_tokens']:,} cached input tokens re-read")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since", required=True, help="UTC start, e.g. 2026-11-28T08:00:00Z")
    parser.add_argument("--until", help="UTC end (default: now)")
    parser.add_argument("--transcript", help="a transcript file (default: this session's)")
    args = parser.parse_args(argv)
    path = args.transcript or transcript_for(os.getcwd())
    if not path:
        print("no transcript found for this folder", file=sys.stderr)
        return 1
    until = parse_time(args.until) if args.until else datetime.now(timezone.utc)
    with open(path, encoding="utf-8") as f:
        print(report(usage(f, parse_time(args.since), until)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

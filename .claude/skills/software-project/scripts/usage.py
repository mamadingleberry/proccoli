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

# What the calls would have cost at the Claude API's list prices, in US
# dollars per million tokens: (input, output, cache read, 5-minute cache
# write, 1-hour cache write). A subscription isn't billed per token, so this
# is an estimate of the work's size in money, not a bill. Checked 2026-11;
# a model not listed here is counted at the default model's prices.
PRICES = {
    "claude-fable-5-2": (8.00, 40.00, 0.20, 10.00, 16.00),
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00, 8.00),
    "claude-opus-5": (5.00, 25.00, 0.50, 6.25, 10.00),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10, 2.50, 4.00),
    "claude-sonnet-5": (2.00, 10.00, 0.20, 2.50, 4.00),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125, 0.20),
}
DEFAULT_MODEL = "claude-opus-5-5"


def prices_for(model: Optional[str]) -> tuple:
    """The price row for ``model``; a dated or suffixed ID matches its base."""
    model = model or DEFAULT_MODEL
    for name in sorted(PRICES, key=len, reverse=True):
        if model == name or model.startswith(name + "-") or model.startswith(name + "["):
            return PRICES[name]
    return PRICES[DEFAULT_MODEL]


def call_cost(model: Optional[str], u: dict) -> float:
    """One call's cost in dollars at list prices. Cache writes are split by
    their time to live when the transcript says so, else counted as 5-minute."""
    fresh, out, read, w5, w1 = prices_for(model)
    created = int(u.get("cache_creation_input_tokens") or 0)
    split = u.get("cache_creation") or {}
    one_hour = int(split.get("ephemeral_1h_input_tokens") or 0)
    five_min = created - one_hour
    return (int(u.get("input_tokens") or 0) * fresh + int(u.get("output_tokens") or 0) * out
            + int(u.get("cache_read_input_tokens") or 0) * read
            + five_min * w5 + one_hour * w1) / 1_000_000


def parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)


def transcript_for(cwd: str, home: str = os.path.expanduser("~")) -> Optional[str]:
    """The newest transcript of the session working in ``cwd``."""
    folder = os.path.join(home, ".claude", "projects", cwd.replace("/", "-"))
    files = glob.glob(os.path.join(folder, "*.jsonl"))
    return max(files, key=os.path.getmtime) if files else None


def usage(lines: Iterable[str], since: datetime, until: datetime) -> dict:
    """Totals per field, the number of model calls, and the span covered."""
    calls: dict[str, tuple] = {}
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
            calls[message.get("id") or entry.get("uuid")] = (message.get("model"),
                                                              message["usage"])
    totals = {f: sum(int(u.get(f) or 0) for _m, u in calls.values()) for f in FIELDS}
    totals["calls"] = len(calls)
    totals["cost_usd"] = round(sum(call_cost(m, u) for m, u in calls.values()), 2)
    totals["models"] = sorted({m for m, _u in calls.values() if m and not m.startswith("<")})
    totals["minutes"] = round((until - since).total_seconds() / 60, 1)
    return totals


def report(t: dict) -> str:
    """One line for a response's summary."""
    fresh = t["input_tokens"] + t["cache_creation_input_tokens"]
    return (f"{t['minutes']:g} min; {t['calls']} model calls; "
            f"{t['output_tokens']:,} output tokens, {fresh:,} new input tokens, "
            f"{t['cache_read_input_tokens']:,} cached input tokens re-read"
            + (f"; ~${t['cost_usd']:.2f} at API prices" if "cost_usd" in t else ""))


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

"""The time-and-tokens report the skills ask for per feature."""

from __future__ import annotations

import importlib.util
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location(
    "usage", os.path.join(ROOT, ".claude", "skills", "software-project", "scripts", "usage.py"))
usage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(usage)


def line(when, mid, out, cached=0, fresh=0):
    return json.dumps({"timestamp": when, "message": {"id": mid, "usage": {
        "input_tokens": fresh, "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": cached, "output_tokens": out}}})


class UsageTest(unittest.TestCase):
    def test_sums_the_calls_in_the_span_once_each(self):
        lines = [line("2026-11-28T08:00:00Z", "a", 10),          # before
                 line("2026-11-28T08:05:00Z", "b", 100, 1000, 5),
                 line("2026-11-28T08:05:00Z", "b", 100, 1000, 5),  # same message again
                 line("2026-11-28T08:20:00Z", "c", 50, 2000),
                 "not json",
                 json.dumps({"type": "user", "message": {"content": "hi"}})]
        t = usage.usage(lines, usage.parse_time("2026-11-28T08:01:00Z"),
                        usage.parse_time("2026-11-28T08:31:00Z"))
        self.assertEqual((t["calls"], t["output_tokens"], t["cache_read_input_tokens"],
                          t["input_tokens"], t["minutes"]), (2, 150, 3000, 5, 30.0))

    def test_the_report_line(self):
        text = usage.report({"input_tokens": 5, "cache_creation_input_tokens": 1000,
                             "cache_read_input_tokens": 250000, "output_tokens": 1500,
                             "calls": 12, "minutes": 7.5, "cost_usd": 0.12})
        self.assertEqual(text, "7.5 min; 12 model calls; 1,500 output tokens, "
                               "1,005 new input tokens, 250,000 cached input tokens re-read; "
                               "~$0.12 at API prices")

    def test_a_call_is_priced_by_its_model(self):
        u = {"input_tokens": 1_000_000, "output_tokens": 1_000_000}
        self.assertAlmostEqual(usage.call_cost("claude-opus-5-5", u), 24.0)
        self.assertAlmostEqual(usage.call_cost("claude-sonnet-5-5", u), 12.0)
        self.assertAlmostEqual(usage.call_cost("claude-opus-5-5[1m]", u), 24.0)

    def test_one_hour_cache_writes_cost_more(self):
        five = {"cache_creation_input_tokens": 1_000_000}
        hour = dict(five, cache_creation={"ephemeral_1h_input_tokens": 1_000_000})
        self.assertAlmostEqual(usage.call_cost("claude-opus-5-5", five), 5.0)
        self.assertAlmostEqual(usage.call_cost("claude-opus-5-5", hour), 8.0)
        self.assertAlmostEqual(usage.call_cost("claude-opus-5-5",
                                               {"cache_read_input_tokens": 1_000_000}), 0.2)

    def test_an_unknown_model_uses_the_default_prices(self):
        u = {"output_tokens": 1_000_000}
        self.assertEqual(usage.call_cost("some-model", u), usage.call_cost(None, u))

    def test_the_totals_carry_cost_and_models(self):
        lines = [json.dumps({"timestamp": "2026-11-28T08:05:00Z", "message": {
            "id": "a", "model": "claude-opus-5-5", "usage": {"output_tokens": 50_000}}})]
        t = usage.usage(lines, usage.parse_time("2026-11-28T08:00:00Z"),
                        usage.parse_time("2026-11-28T09:00:00Z"))
        self.assertEqual((t["cost_usd"], t["models"]), (1.0, ["claude-opus-5-5"]))

    def test_the_transcript_folder_follows_the_working_folder(self):
        import tempfile
        home = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(home))
        folder = os.path.join(home, ".claude", "projects", "-work-app")
        os.makedirs(folder)
        open(os.path.join(folder, "s.jsonl"), "w").close()
        self.assertEqual(usage.transcript_for("/work/app", home), os.path.join(folder, "s.jsonl"))
        self.assertIsNone(usage.transcript_for("/elsewhere", home))


if __name__ == "__main__":
    unittest.main()

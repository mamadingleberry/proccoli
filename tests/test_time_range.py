"""Graph time ranges in Proccoli: the axis labels for long ranges, and
Lightweight Mode's cap on a custom range. The range's number and unit are
the library's (``core.time_range``), tested there."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli.core.profile import Profile, profile_settings  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402
from mamadingleberry_app.core.ticker import time_range_s  # noqa: E402
from mamadingleberry_app.core.axes import format_span, span_unit, time_ticks  # noqa: E402


class LongAxesTest(unittest.TestCase):
    def test_days_above_two_days(self):
        self.assertEqual(span_unit(2 * 86400), "h")
        self.assertEqual(span_unit(3 * 86400), "d")
        self.assertEqual(format_span(3 * 86400), "3 d")

    def test_round_labels_for_long_ranges(self):
        labels = [label for _, label in time_ticks(3 * 3600, 600)]
        self.assertEqual(labels[0], "3 h")
        labels = [label for _, label in time_ticks(2 * 86400, 600)]
        self.assertEqual(labels, ["48 h", "36 h", "24 h", "12 h", "now"])
        labels = [label for _, label in time_ticks(30 * 86400, 600)]
        self.assertEqual(labels, ["28 d", "21 d", "14 d", "7 d", "now"])


class LightweightCapTest(unittest.TestCase):
    def test_a_custom_range_reads_as_a_minute_and_comes_back(self):
        base = Settings.for_tests({"graph-time-range": "custom",
                                   "graph-time-range-custom": 7200})
        self.assertEqual(time_range_s(profile_settings(base, Profile.lightweight())), 60)
        self.assertEqual(time_range_s(base), 7200)                  # the user's choice kept
        base.set("graph-time-range-custom", 30)                     # short enough already
        self.assertEqual(time_range_s(profile_settings(base, Profile.lightweight())), 30)


if __name__ == "__main__":
    unittest.main()

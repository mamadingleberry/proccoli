"""The library's ChartSettings on Proccoli's own settings: its time range
and update interval keys and values. The rest of ChartSettings is tested
in the library."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mamadingleberry_app.ui.chart_settings import ChartSettings  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402


class ChartSettingsTest(unittest.TestCase):

    def test_span_follows_settings(self):
        s = Settings.for_tests({"graph-time-range": "1-minute", "update-interval": "1-second"})
        charts = ChartSettings(s)
        self.assertEqual(charts.span_s, 60.0)
        s.set("update-interval", "5-seconds")
        self.assertEqual(charts.span_s, 60.0)            # the time range holds
        s.set("graph-time-range", "10-minutes")
        self.assertEqual(charts.span_s, 600.0)
        charts.release()


if __name__ == "__main__":
    unittest.main()

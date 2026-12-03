"""Proccoli's settings against the shared library's ticker."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mamadingleberry_app.core.ticker import UPDATE_INTERVALS_MS, interval_for  # noqa: E402

from proccoli.core.settings import Settings  # noqa: E402


class ScheduleTest(unittest.TestCase):
    def test_every_schema_interval_has_milliseconds(self):
        settings = Settings.for_tests()
        nicks = settings.spec.keys["update-interval"].choices
        self.assertEqual(sorted(nicks), sorted(UPDATE_INTERVALS_MS))
        self.assertEqual(interval_for("bogus"), 1000)
        self.assertEqual(min(UPDATE_INTERVALS_MS.values()), 1000)     # never faster


if __name__ == "__main__":
    unittest.main()

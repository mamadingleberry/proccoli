"""Smoke tests for Proccoli's own widgets (the library tests its
charts). They run only on the private headless display (``make
ui-test``); a plain ``make test`` skips them."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

from proccoli.core.settings import Settings  # noqa: E402

# Only on the private headless display (tests/run-headless.sh sets this),
# never on the desktop, where these tests would open real windows.
HAVE_DISPLAY = os.environ.get("PROCCOLI_UI_TESTS") == "1" and Gtk.init_check()
if HAVE_DISPLAY:
    Adw.init()
    from proccoli.devices.demo import SineMonitor
    from proccoli.ui.pages.demo import DemoPage


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class DemoPageTest(unittest.TestCase):
    def test_updates_from_monitor_and_settings(self):
        settings = Settings.for_tests()
        monitor = SineMonitor(history_points=60)
        page = DemoPage(monitor, settings)
        for t in range(5):
            monitor.refresh(float(t))
        self.assertEqual(page.samples.get_value(), "5")
        self.assertTrue(page.usage.pane.info_label.get_label().endswith("%"))
        summary = page.sidebar_summary()
        self.assertEqual(summary.usage, monitor.latest.usage)
        self.assertEqual(summary.series, [monitor.history.series("usage")])

        settings.set("show-graph-grids", True)
        self.assertTrue(page.usage.graph.show_grid)
        settings.set("base", "binary")
        self.assertIn("iB/s", page.io.start.info_label.get_label())
        # The hover box follows the same unit preferences.
        read = page.io.start.graph
        self.assertTrue(read.hover)
        self.assertEqual(read.format_for(0, 2048.0), "2.0 KiB/s")
        settings.set("network-bits", True)                # not a network page
        self.assertEqual(read.format_for(0, 2048.0), "2.0 KiB/s")
        self.assertEqual(page.usage.graph.format_for(0, 42.0), "42 %")


if __name__ == "__main__":
    unittest.main()



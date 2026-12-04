"""The screenshot tool's shot of a window whose readings keep changing.
Runs only on the private headless display (``make ui-test``); a plain
``make test`` skips it."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "ui"))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

# Only on the private headless display (tests/run-headless.sh sets this),
# never on the desktop, where these tests would open real windows.
HAVE_DISPLAY = os.environ.get("PROCCOLI_UI_TESTS") == "1" and Gtk.init_check()
if HAVE_DISPLAY:
    Adw.init()
    import shoot
    from mamadingleberry_app.core.ticker import Ticker


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class ShootSettledTest(unittest.TestCase):

    def test_a_window_whose_readings_keep_changing_is_saved(self):
        # A reading every 20 ms, far faster than the headless display's
        # frames: each one changes a label, so a new layout is nearly
        # always waiting, and GTK draws nothing while it is.
        win = Gtk.Window()
        self.addCleanup(win.destroy)
        label = Gtk.Label(label="0")
        win.set_child(label)
        win.set_default_size(320, 200)
        ticker = Ticker(20)
        self.addCleanup(ticker.stop)
        count = [0]

        def reading(_ticker, _now):
            count[0] += 1
            label.set_label("reading " * (count[0] % 7 + 1))
        ticker.connect("tick", reading)
        win.present()
        ticker.start()
        shoot.pump(1.5)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = os.path.join(folder.name, "changing.png")
        self.assertTrue(shoot.shoot_settled(win, ticker, path, timeout=4.0))
        self.assertTrue(os.path.getsize(path) > 0)
        self.assertFalse(ticker.running)


if __name__ == "__main__":
    unittest.main()

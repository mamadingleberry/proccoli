"""--demo shows every page: the made-up computer's processor, memory,
drives, network, battery, apps and processes, in the real pages."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, Gtk  # noqa: E402

HAVE_DISPLAY = os.environ.get("PROCCOLI_UI_TESTS") == "1" and Gtk.init_check()
if HAVE_DISPLAY:
    Adw.init()


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class DemoWindowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Adw.Application(flags=Gio.ApplicationFlags.NON_UNIQUE)
        cls.app.register(None)

    def test_every_page_is_real(self):
        from helpers import make_context
        from proccoli.core.settings import Settings
        from proccoli.ui.page import PlaceholderPage
        from proccoli.ui.pages.apps import AppsPage
        from proccoli.ui.pages.processes import ProcessesPage
        from proccoli.ui.window import MainWindow
        ctx = make_context(self, demo=True, demo_computer=True, settings=Settings.for_tests())
        ctx.start()
        win = MainWindow(self.app, ctx)
        self.addCleanup(win.destroy)
        order = win.sidebar.order()
        for page_id in ("apps", "processes", "cpu", "memory", "drive-nvme0n1", "net-wlp2s0",
                        "battery-BAT0", "gpu-demo"):
            with self.subTest(page=page_id):
                self.assertIn(page_id, order)
                self.assertNotIsInstance(win.page(page_id), PlaceholderPage)
        from helpers import pump
        win.present()
        win.select_page("apps")
        for _ in range(3):
            ctx.ticker.tick_now()
            pump(timeout=0.2)
        apps = win.page("apps")
        self.assertIsInstance(apps, AppsPage)
        names = {row.data.name for row in apps.store}
        self.assertTrue({"Firefox", "Files", "Terminal"} <= names, names)
        win.select_page("processes")
        for _ in range(2):
            ctx.ticker.tick_now()
            pump(timeout=0.2)
        processes = win.page("processes")
        self.assertIsInstance(processes, ProcessesPage)
        self.assertIn("ffmpeg", {row.data.name for row in processes.store})


if __name__ == "__main__":
    unittest.main()

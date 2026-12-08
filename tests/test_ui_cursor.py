"""The hand cursor on things you click that don't look like buttons: the
Overview's and group pages' cards, the busiest tables' rows, the legend
chips, the GPU page's Detailed Statistics row, the sidebar's entries."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

HAVE_DISPLAY = os.environ.get("PROCCOLI_UI_TESTS") == "1" and Gtk.init_check()
if HAVE_DISPLAY:
    Adw.init()


def cursor_name(widget):
    cursor = widget.get_cursor()
    return cursor.get_name() if cursor is not None else None


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class HandCursorTest(unittest.TestCase):
    def test_overview_cards(self):
        from proccoli.core.settings import Settings
        from proccoli.ui.pages.overview import OverviewPage
        from test_overview import FakePage
        page = OverviewPage(Settings.for_tests(), lambda _id: None)
        self.addCleanup(page.shutdown)
        page.sync([(FakePage("a"), 0)])
        self.assertEqual(cursor_name(page.cards["a"]), "pointer")

    def test_busiest_rows(self):
        from proccoli.ui.widgets.top_table import TopTable
        table = TopTable("Apps", 3, lambda: None)
        for row in table.rows:
            self.assertEqual(cursor_name(row), "pointer")

    def test_legend_chips(self):
        from mamadingleberry_app.ui.widgets.graph import PaneGraph
        from mamadingleberry_app.ui.widgets.legend import LegendItem
        self.assertEqual(cursor_name(LegendItem(PaneGraph(), 0, "CPU 0")), "pointer")

    def test_sidebar_entries(self):
        from proccoli.core.settings import Settings
        from proccoli.ui.sidebar import StackSidebar
        from test_ui_shell import FakeDevicePage
        sidebar = StackSidebar(Settings.for_tests())
        sidebar.add_item(FakeDevicePage("sda", title="Drive", usage=10.0))
        self.assertEqual(cursor_name(sidebar.items["sda"]), "pointer")

    def test_plain_buttons_keep_the_arrow(self):
        # GNOME's buttons look clickable already: they keep the default.
        self.assertIsNone(cursor_name(Gtk.Button(label="Restart Now")))


if __name__ == "__main__":
    unittest.main()

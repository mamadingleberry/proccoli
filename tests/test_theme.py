"""Proccoli's look on the library's ``Theme``: the styles and palettes its
schema offers, and the window's theme. The styles, palettes, ``Theme`` and
``ThemeCss`` themselves, and their tests, are the library's."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from helpers import FakeStyleManager  # noqa: E402

from mamadingleberry_app.core.palette import PALETTES  # noqa: E402
from mamadingleberry_app.core.styles import STYLES  # noqa: E402
from mamadingleberry_app.ui.theme import COLOR_SCHEMES  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402


class SchemaTest(unittest.TestCase):
    def test_every_style_is_a_setting_with_a_scheme(self):
        self.assertEqual([s.id for s in STYLES],
                         Settings.for_tests().spec.keys["color-scheme"].choices)
        self.assertEqual(Settings.for_tests().get("color-scheme"), "system")
        for s in STYLES:
            self.assertIn(s.base, COLOR_SCHEMES, s.id)

    def test_palettes_have_unique_ids_matching_the_schema(self):
        ids = [p.id for p in PALETTES]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(ids, Settings.for_tests().spec.keys["palette"].choices)
        self.assertEqual(Settings.for_tests().get("palette"), "system")
        self.assertEqual(len(set(p.name for p in PALETTES)), len(PALETTES))


class WindowThemeTest(unittest.TestCase):
    def test_a_color_rule_for_every_sidebar_meter(self):
        """The sidebar's progress bars wrap their color class at
        ``ENTRY_CSS_COUNT``; the window's theme has a rule for each."""
        import gi
        gi.require_version("Gtk", "4.0")
        from proccoli.ui.widgets.meter import ENTRY_CSS_COUNT
        from proccoli.ui.window import new_theme
        theme = new_theme(Settings.for_tests({"palette": "tango"}), FakeStyleManager())
        self.addCleanup(theme.shutdown)
        css = theme.css()
        self.assertIn(".entry-color-0 > trough > progress { background-color: #3465a4; }", css)
        self.assertIn(f".entry-color-{ENTRY_CSS_COUNT - 1} ", css)
        self.assertNotIn(f".entry-color-{ENTRY_CSS_COUNT} ", css)


if __name__ == "__main__":
    unittest.main()

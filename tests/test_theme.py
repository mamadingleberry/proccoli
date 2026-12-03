"""Proccoli's look on the library's ``Theme``: the styles and palettes its
schema offers, the window's theme, and ``ThemeCss``. The styles, palettes
and ``Theme`` themselves, and their tests, are the library's."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from helpers import FakeStyleManager  # noqa: E402

from mamadingleberry_app.core.palette import PALETTES  # noqa: E402
from mamadingleberry_app.core.styles import STYLES  # noqa: E402
from mamadingleberry_app.ui.theme import COLOR_SCHEMES, Theme  # noqa: E402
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


def css_has_color(css: str, hex_color: str) -> bool:
    """GTK prints a loaded provider back in its own form: GTK 4.14 (Ubuntu
    24.04) drops ``:root`` custom properties it can't parse and writes
    ``@define-color`` as ``rgb(r,g,b)``; newer GTK keeps the hex."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return hex_color in css or f"rgb({r},{g},{b})" in css


class ThemeCssTest(unittest.TestCase):
    def test_color_match_accepts_both_forms(self):
        self.assertTrue(css_has_color("a: #3465a4;", "#3465a4"))
        self.assertTrue(css_has_color("@define-color x rgb(52,101,164);", "#3465a4"))
        self.assertFalse(css_has_color("rgb(52,101,165)", "#3465a4"))

    def test_variables_only_where_gtk_reads_them(self):
        import gi
        gi.require_version("Gtk", "4.0")
        from proccoli.ui.style import ThemeCss
        settings = Settings.for_tests({"palette": "tango"})
        theme = Theme(settings, FakeStyleManager())
        self.addCleanup(theme.shutdown)
        old = ThemeCss(theme, display=None, css_variables=False)   # GTK 4.14
        self.addCleanup(old.shutdown)
        self.assertIn(":root", theme.css())                       # what newer GTK gets
        self.assertNotIn(":root", old.provider.to_string())
        self.assertTrue(css_has_color(old.provider.to_string(), "#3465a4"))

    def test_provider_follows_the_palette(self):
        import gi
        gi.require_version("Gtk", "4.0")
        from proccoli.ui.style import ThemeCss
        settings = Settings.for_tests()
        theme = Theme(settings, FakeStyleManager())
        css = ThemeCss(theme)
        self.addCleanup(theme.shutdown)
        self.assertNotIn("accent", css.provider.to_string())          # System
        settings.set("palette", "tango")
        self.assertTrue(css_has_color(css.provider.to_string(), "#3465a4"))
        css.shutdown()
        settings.set("palette", "nord")
        self.assertFalse(css_has_color(css.provider.to_string(), "#5e81ac"))  # no longer followed



if __name__ == "__main__":
    unittest.main()

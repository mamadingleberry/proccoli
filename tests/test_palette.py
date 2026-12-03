"""Proccoli's palettes and the Theme's colors. The palettes themselves,
and their tests, are the library's (``mamadingleberry_app.core.palette``);
here: that Proccoli's schema offers each, and how the Theme uses them."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from helpers import FakeStyleManager  # noqa: E402

from mamadingleberry_app.core.palette import (PALETTES, hex_to_rgb,  # noqa: E402
                                              offline_rgba, secondary)
from proccoli.core.settings import Settings  # noqa: E402

ADWAITA_BLUE = hex_to_rgb("#3584e4")
UBUNTU_ORANGE = hex_to_rgb("#e95420")


class PaletteDataTest(unittest.TestCase):
    def test_palettes_have_unique_ids_matching_the_schema(self):
        ids = [p.id for p in PALETTES]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(ids, Settings.for_tests().spec.keys["palette"].choices)
        self.assertEqual(Settings.for_tests().get("palette"), "system")
        self.assertEqual(len(set(p.name for p in PALETTES)), len(PALETTES))


class OfflineColorTest(unittest.TestCase):
    """The "wasn't running" dither."""

    def test_the_theme_follows_palette_and_style(self):
        from proccoli.ui.theme import Theme
        sm = FakeStyleManager()
        theme = Theme(Settings.for_tests({"palette": "nord"}), sm)
        self.addCleanup(theme.shutdown)
        self.assertEqual(theme.accent_rgb(), hex_to_rgb("#5e81ac"))   # Nord's light blue
        self.assertEqual(theme.offline_rgba(), offline_rgba(theme.accent_rgb(), False))
        sm.set_system_dark(True)
        self.assertEqual(theme.offline_rgba(), offline_rgba(hex_to_rgb("#88c0d0"), True))


class ThemeColorsTest(unittest.TestCase):
    def setUp(self):
        from proccoli.ui.theme import Theme
        self.settings = Settings.for_tests()
        self.sm = FakeStyleManager(accent=UBUNTU_ORANGE)
        self.theme = Theme(self.settings, self.sm)
        self.addCleanup(self.theme.shutdown)
        self.changes = 0

        def count(*_):
            self.changes += 1
        self.theme.connect("changed", count)

    def test_system_palette_follows_the_desktop_accent(self):
        self.assertEqual(self.theme.series_rgb(0), UBUNTU_ORANGE)
        self.assertEqual(self.theme.accent_css(), "")
        self.sm.set_accent(ADWAITA_BLUE)
        self.assertEqual(self.changes, 1)
        self.assertEqual(self.theme.accent_rgb(), ADWAITA_BLUE)

    def test_picking_a_palette_recolors_and_signals(self):
        self.settings.set("palette", "solarized")
        self.assertEqual(self.changes, 1)
        self.assertEqual(self.theme.series_rgb(0), hex_to_rgb("#268bd2"))
        self.assertEqual(self.theme.series_rgb(6), self.theme.series_rgb(0))   # wraps
        css = self.theme.accent_css()
        self.assertIn("--accent-bg-color: #268bd2", css)
        self.assertRegex(css, re.compile(r"@define-color accent_bg_color #268bd2"))

    def test_entry_colors_and_css(self):
        self.settings.set("palette", "tango")
        self.assertEqual(self.theme.entry_rgb(0), hex_to_rgb("#3465a4"))
        self.assertEqual(self.theme.entry_rgb(1), hex_to_rgb("#cc0000"))
        self.assertEqual(self.theme.entry_rgb(0, series=1), secondary(hex_to_rgb("#3465a4"), False))
        css = self.theme.css()
        self.assertIn(".entry-color-0 > trough > progress { background-color: #3465a4; }", css)
        self.assertIn(".entry-color-23 ", css)

    def test_dark_style_uses_the_bright_colors(self):
        self.settings.set("palette", "gnome")
        self.settings.set("color-scheme", "dark")
        self.assertEqual(self.changes, 2)
        self.assertEqual(self.theme.series_rgb(0), hex_to_rgb("#2a7bde"))
        self.assertIn("#2a7bde", self.theme.accent_css())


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
        from proccoli.ui.theme import Theme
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
        from proccoli.ui.theme import Theme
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

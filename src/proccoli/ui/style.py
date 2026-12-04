"""Proccoli's look: its theme (``new_theme``), the widgets' CSS, and its
icons when run from a source checkout. The CSS (legends, sections, the
slim meter bar) and the theme's colors (``ThemeCss``) are the library's
(``mamadingleberry_app.ui.widgets.CSS``, ``mamadingleberry_app.ui.style``)."""

from __future__ import annotations

from gi.repository import Gdk, Gtk

from mamadingleberry_app.ui import style, widgets
from mamadingleberry_app.ui.theme import Theme

# Sidebar entries that get their own color rule (more wrap around).
ENTRY_CSS_COUNT = 24

# The settings the library's Theme reads, by name: the schema must keep them.
THEME_SETTINGS = {"style_key": "color-scheme", "palette_key": "palette"}


def new_theme(settings, style_manager) -> Theme:
    """Proccoli's look: the library's ``Theme``, with a color rule for each
    sidebar entry's progress bar."""
    return Theme(settings, style_manager, entry_count=ENTRY_CSS_COUNT, **THEME_SETTINGS)


def add_source_icons() -> None:
    """Running from a source checkout: let GTK find data/icons (an installed
    app has them in the system icon theme)."""
    import os
    display = Gdk.Display.get_default()
    icons = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                         "data", "icons")
    if display is not None and os.path.isdir(icons):
        Gtk.IconTheme.get_for_display(display).add_search_path(os.path.normpath(icons))


def install_css() -> None:
    """Add the widgets' CSS for the whole display (nothing without one)."""
    style.install_css(widgets.CSS)

"""Proccoli's look: its own CSS, its theme (``new_theme``), and its icons
when run from a source checkout. Loading the CSS, and the theme's colors
(``ThemeCss``), are the library's (``mamadingleberry_app.ui.style``)."""

from __future__ import annotations

from gi.repository import Gdk, Gtk

from mamadingleberry_app.ui import style
from mamadingleberry_app.ui.theme import Theme

# Sidebar entries that get their own color rule (more wrap around).
ENTRY_CSS_COUNT = 24

CSS = """
/* The Intel Details tab: intel_gpu_top_gui's look. */
.graph-section { padding: 12px 6px 6px 6px; }
.legend-item { padding: 2px 8px; min-height: 0; }
/* The per-CPU legend: no slot padding, so it takes little of the
   chart's area. */
flowbox.graph-legend > flowboxchild { padding: 0; margin: 0; }
.legend-off { opacity: 0.45; }
.device-caption { padding: 0 12px; }
.compact .graph-section { padding: 4px 0 0 0; }
.compact .legend-item { padding: 0 6px; }

/* Sections: a page's related graphs in one tinted block. A faint
   border keeps the block visible where the tint is too weak to see
   (high-contrast styles). */
.section-block {
  padding: 12px;
  border-radius: 14px;
  background-color: alpha(currentColor, 0.035);
  border: 1px solid alpha(currentColor, 0.07);
}
/* The GPU Details grid's blocks: tighter, the grid is dense. */
.section-block.chart-section { padding: 6px 6px 6px 6px; border-radius: 12px; }
.section-block.chart-section > box:first-child { margin: 2px 4px 0 4px; }
.compact .section-block { padding: 4px; }

/* Sidebar meters: a thinner progress bar than the default. */
progressbar.slim > trough,
progressbar.slim > trough > progress {
  min-height: 5px;
}
"""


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
    """Add Proccoli's CSS for the whole display (nothing without one)."""
    style.install_css(CSS)

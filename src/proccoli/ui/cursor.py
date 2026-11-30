"""The hand cursor on things you click that don't look like buttons.

GNOME's buttons look clickable and keep the usual arrow. A card that opens
a page, a row of the busiest tables, a legend chip or a sidebar entry
doesn't, so the cursor turns into a hand over it, as over a link.
"""

from __future__ import annotations

POINTER = "pointer"           # the CSS cursor name: a hand


def clickable(widget):
    """Give ``widget`` the hand cursor; returns it."""
    widget.set_cursor_from_name(POINTER)
    return widget

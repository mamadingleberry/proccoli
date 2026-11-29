"""Text from outside Proccoli, shown safely where libadwaita reads markup.

Several libadwaita widgets read their text as Pango markup: a preferences
group's title and description, a row's title and subtitle, a status
page's description, a toast's title. Text that someone else chose (another
user's process name, a USB drive's model, a tool's error message) must
show as written there: never as formatting, and never as a link. Rows get
``use_markup=False``; the others get their text through ``plain()``.
"""

from __future__ import annotations

from typing import Optional

from gi.repository import GLib


def plain(text: Optional[str]) -> str:
    """``text`` escaped for a widget that reads markup ("" for None)."""
    return GLib.markup_escape_text(text or "")

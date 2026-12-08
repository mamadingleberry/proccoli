"""What Proccoli's graph toolbar holds. Display-free.

The items and how a toolbar lists, shows and hides them are the shared
library's (``mamadingleberry_app.core.toolbar_items``): each changes one
setting, the same one Preferences does, so the toolbar, Preferences and
every graph agree. Proccoli adds one: *Logical CPUs*, ``fixed`` (always
shown at the end, never listed or stored) and only on the Processor
pane, whose page kind is ``cpu``.

``toolbar-items`` holds the shown items in the user's order; the rest
are hidden.
"""

from __future__ import annotations

from mamadingleberry_app.core.toolbar_items import (
    CHART_ITEMS, SETTING, SHOW_SETTING, TIME_RANGE_CHOICES, ToolbarItem, ToolbarItems,
    applies)

__all__ = ["GRAPH_TIME_RANGES", "ITEMS", "PINNED_NOTE", "SETTING", "SHOW_SETTING",
           "ToolbarItem", "applies", "toolbar_shown"]

# (nick, label), in the order the menu lists them; Preferences uses them too.
GRAPH_TIME_RANGES = TIME_RANGE_CHOICES

# Why a toolbar control is grayed out: the setting it changes is pinned.
PINNED_NOTE = "fixed by Lightweight Mode"

ITEMS = ToolbarItems((
    *CHART_ITEMS,
    ToolbarItem("logical-cpus", "Logical CPUs", "show-logical-cpus", "toggle",
                "Show Each Logical CPU", places=frozenset({"cpu"}), fixed=True),
))


def toolbar_shown(settings) -> bool:
    """Whether the window shows the graph toolbar (not in Lightweight
    Mode, nor with *Show Toolbar* off): pages with a control the toolbar
    also has show their own only when it doesn't."""
    from ..core.profile import profile_of
    return profile_of(settings).graph_toolbar and bool(settings.get(SHOW_SETTING))


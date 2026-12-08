"""Pages built on first visit and dropped after (Lightweight Mode).

GTK's own memory is mostly the widget trees of pages and what drawing them
leaves behind, so in Lightweight Mode a page exists only while it's being
looked at, and a little after:

- ``StubPage`` stands in for a page that isn't built: its sidebar entry
  and Overview card work from the monitor alone (``ui.summaries``), and it
  draws nothing.
- ``LazyPages`` (the shared library's) decides when: the window tells
  it which page became visible (``shown``); it returns the page to build
  now, and calls ``on_drop`` for the one left after ``drop_s`` seconds.
  Building and swapping are the window's (``replace_page``).
"""

from __future__ import annotations

from typing import Callable, Optional

from gi.repository import Gtk

from mamadingleberry_app.core.lazy import LazyPages

from .page import PageKind, ResourcePage, SidebarSummary

__all__ = ["LazyPages", "StubPage"]


class StubPage(ResourcePage):
    """An unbuilt page: the entry's name, icon and summary, nothing drawn."""

    def __init__(self, page_id: str, kind: PageKind, title: str, icon_name: str,
                 description: str = "", sort_name: str = "",
                 summary: Optional[Callable[[], Optional[SidebarSummary]]] = None,
                 source=None) -> None:
        """``summary()`` answers ``sidebar_summary``; ``source`` (a
        monitor) has an ``updated`` signal that means it changed."""
        super().__init__(page_id, kind, title, icon_name, description, sort_name)
        self._summary = summary
        self.set_child(Gtk.Box())
        if source is not None:
            self.track(source, source.connect("updated", lambda *_: self.summary_changed()))

    def sidebar_summary(self) -> Optional[SidebarSummary]:
        return self._summary() if self._summary is not None else None

    @classmethod
    def for_monitor(cls, monitor, settings) -> "StubPage":
        from .summaries import sort_name_for, summary_for
        info = monitor.info
        return cls(info.id, PageKind(info.kind.value), info.name, info.icon_name,
                   info.description, sort_name_for(monitor),
                   lambda: summary_for(monitor, settings), monitor)

"""Sections: the block every page's graphs are grouped in.

A ``Section`` is a titled block on a tinted background: a header (title,
and at its end an optional summary such as a total), an optional
description, then its body. Pages build their content from sections, so
related graphs read as one group and every page looks alike:

- ``ListSection``: rows in a boxed list (a device page's graphs and
  readings, its properties);
- ``CardSection``: a homogeneous ``FlowBox`` of cards (the Overview's and
  a sidebar group's cards);
- ``ChartSection``: GPU Details chart cards stacked in a column, laid out
  by ``ChartGrid``.

``SectionGrid`` lays out ``CardSection``s on a grid of columns: a section
with as many cards as there are columns, or more, takes whole bands;
smaller ones sit side by side (``layout.pack_sections``), so one card of
Storage, one of Network and one of Graphics share a band instead of
each leaving most of a row empty. Its minimum width is one card's, so the
window can always be made narrower; the page plans the columns again
then.
"""

from __future__ import annotations

from typing import Optional, Sequence

from gi.repository import Adw, Gdk, Gtk, Pango

from mamadingleberry_app.ui.layout import MAX_CONTENT_WIDTH, band_rows, block_width, card_width, pack_sections

SECTION_SPACING = 12          # between blocks
SECTION_INNER_SPACING = 8     # between the header and the body


class Section(Gtk.Box):
    """A titled block: header (title, summary), description, body."""

    def __init__(self, title: str = "", description: str = "",
                 body: Optional[Gtk.Widget] = None) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL,
                         spacing=SECTION_INNER_SPACING,
                         accessible_role=Gtk.AccessibleRole.GROUP)
        self.add_css_class("section-block")
        self.header = Gtk.Box(spacing=12)
        self.title_label = Gtk.Label(xalign=0, hexpand=True,
                                     ellipsize=Pango.EllipsizeMode.END)
        self.title_label.add_css_class("heading")
        self.summary_label = Gtk.Label(xalign=1, visible=False,
                                       ellipsize=Pango.EllipsizeMode.START)
        for cls in ("dim-label", "numeric"):
            self.summary_label.add_css_class(cls)
        self.header.append(self.title_label)
        self.header.append(self.summary_label)
        self.append(self.header)
        self.description_label = Gtk.Label(xalign=0, wrap=True, visible=False)
        for cls in ("dim-label", "caption"):
            self.description_label.add_css_class(cls)
        self.append(self.description_label)
        self.body: Optional[Gtk.Widget] = None
        self.set_title(title)
        self.set_description(description)
        if body is not None:
            self.set_body(body)

    @property
    def title(self) -> str:
        return self.title_label.get_label()

    def set_title(self, title: str) -> None:
        self.title_label.set_label(title)
        self.header.set_visible(bool(title) or self.summary_label.get_visible())
        self.update_property([Gtk.AccessibleProperty.LABEL], [title])

    def set_summary(self, text: str) -> None:
        """Text at the header's end ("Read 2 MB/s · Write 0 B/s"); "" hides it."""
        text = text or ""
        if self.summary_label.get_label() != text:
            self.summary_label.set_label(text)
        self.summary_label.set_visible(bool(text))
        self.header.set_visible(bool(self.title) or bool(text))

    @property
    def summary(self) -> str:
        return self.summary_label.get_label() if self.summary_label.get_visible() else ""

    def set_description(self, text: Optional[str]) -> None:
        """A dimmed line under the title; None or "" hides it."""
        self.description_label.set_label(text or "")
        self.description_label.set_visible(bool(text))
        self.update_property([Gtk.AccessibleProperty.DESCRIPTION], [text or ""])

    def set_body(self, widget: Gtk.Widget) -> None:
        if self.body is not None:
            self.remove(self.body)
        self.body = widget
        self.append(widget)

    def chrome(self, width: int) -> tuple[int, int]:
        """``(width, height)`` the block adds around its body (its padding,
        border, header and description) when ``width`` wide."""
        if self.body is None:
            return 0, self.measure(Gtk.Orientation.VERTICAL, -1)[1]
        horizontal = Gtk.Orientation.HORIZONTAL
        # The body is the widest part, so the minimums differ by the sides.
        chrome_w = self.measure(horizontal, -1)[0] - self.body.measure(horizontal, -1)[0]
        width = max(width, self.measure(horizontal, -1)[0])
        inner = max(width - chrome_w, self.body.measure(Gtk.Orientation.HORIZONTAL, -1)[0])
        total = self.measure(Gtk.Orientation.VERTICAL, width)[1]
        return chrome_w, total - self.body.measure(Gtk.Orientation.VERTICAL, inner)[1]


class ListSection(Section):
    """A section of rows in a boxed list: a device page's graphs and
    readings. ``add`` and ``remove`` as on an ``Adw.PreferencesGroup``."""

    def __init__(self, title: str = "", description: str = "") -> None:
        self.group = Adw.PreferencesGroup()
        super().__init__(title, description, body=self.group)

    def add(self, widget: Gtk.Widget) -> None:
        self.group.add(widget)

    def remove(self, widget: Gtk.Widget) -> None:
        if widget is self.header or widget is self.description_label or widget is self.body:
            Gtk.Box.remove(self, widget)
        else:
            self.group.remove(widget)


class CardSection(Section):
    """A section of cards in a homogeneous ``FlowBox`` (``flow``); the
    page adds, orders and removes the cards."""

    def __init__(self, title: str = "", spacing: int = 12) -> None:
        self.flow = Gtk.FlowBox(homogeneous=True, min_children_per_line=1,
                                max_children_per_line=1, column_spacing=spacing,
                                row_spacing=spacing, selection_mode=Gtk.SelectionMode.NONE,
                                activate_on_single_click=True, valign=Gtk.Align.START)
        super().__init__(title, body=self.flow)

    def cards(self) -> list[Gtk.Widget]:
        """The cards, in order."""
        out, child = [], self.flow.get_first_child()
        while child is not None:
            out.append(child.get_child())
            child = child.get_next_sibling()
        return out

    @property
    def count(self) -> int:
        return len(self.cards())

    def place(self, card: Gtk.Widget, index: int) -> None:
        """Put ``card`` at ``index``, adding it or moving it there."""
        child = card.get_parent()
        if child is not None and child.get_parent() is self.flow:
            if child.get_index() == index:
                return
            self.flow.remove(child)
            child.set_child(None)
        elif child is not None:          # in another section's flow
            child.get_parent().remove(child)
            child.set_child(None)
        self.flow.insert(card, index)

    def take(self, card: Gtk.Widget) -> None:
        """Remove ``card`` from this section."""
        child = card.get_parent()
        if child is not None and child.get_parent() is self.flow:
            self.flow.remove(child)
            child.set_child(None)

    def set_span(self, span: int) -> None:
        """Cards per line in this section's block."""
        if self.flow.get_max_children_per_line() != span:
            self.flow.set_max_children_per_line(max(1, span))


class SectionGrid(Gtk.Widget):
    """``CardSection``s on a grid of ``columns``, packed into bands by
    ``layout.pack_sections``. Blocks in a band share its height."""

    __gtype_name__ = "ProccoliSectionGrid"

    def __init__(self, spacing: int = SECTION_SPACING, card_spacing: int = 12) -> None:
        super().__init__(hexpand=True)
        self.spacing = spacing
        self.card_spacing = card_spacing
        self.sections: list[CardSection] = []
        self.columns = 1

    def set_sections(self, sections: Sequence[CardSection]) -> None:
        sections = list(sections)
        if sections == self.sections:
            return
        for s in self.sections:
            if s not in sections:
                s.unparent()
        for s in sections:              # parent in order: focus follows reading order
            if s.get_parent() is self:
                s.unparent()
            s.set_parent(self)
        self.sections = sections
        self.set_columns(self.columns, force=True)

    def set_columns(self, columns: int, force: bool = False) -> None:
        """The grid's columns, as the page planned them."""
        columns = max(1, columns)
        if columns == self.columns and not force:
            return
        self.columns = columns
        for place in pack_sections(self.counts(), columns):
            self.sections[place.section].set_span(place.span)
        self.queue_resize()

    def counts(self) -> list[int]:
        return [s.count for s in self.sections]

    def do_dispose(self) -> None:
        for s in self.sections:
            s.unparent()
        self.sections = []
        Gtk.Widget.do_dispose(self)

    # -- layout -------------------------------------------------------------

    def _columns_for(self, width: int) -> int:
        """The planned columns, fewer if a block wouldn't fit ``width``."""
        columns = self.columns
        while columns > 1:
            places = pack_sections(self.counts(), columns)
            if all(self.sections[p.section].measure(Gtk.Orientation.HORIZONTAL, -1)[0]
                   <= block_width(width, columns, p.span, self.spacing) for p in places):
                break
            columns -= 1
        return columns

    def layout(self, width: int) -> list[tuple[CardSection, int, int, int, int]]:
        """``(section, x, y, width, height)`` of each shown block."""
        visible = [s for s in self.sections if s.get_visible()]
        if not visible or width <= 0:
            return []
        columns = self._columns_for(width)
        places = pack_sections(self.counts(), columns)
        slot = card_width(width, columns, self.spacing)
        heights = [0] * len(band_rows(places))
        sizes = {}
        for p in places:
            w = int(block_width(width, columns, p.span, self.spacing))
            section = self.sections[p.section]
            w = max(w, section.measure(Gtk.Orientation.HORIZONTAL, -1)[0])
            h = section.measure(Gtk.Orientation.VERTICAL, w)[1]
            sizes[p.section] = w
            heights[p.band] = max(heights[p.band], h)
        out, y = [], 0
        tops = []
        for h in heights:
            tops.append(y)
            y += h + self.spacing
        for p in places:
            section = self.sections[p.section]
            if not section.get_visible():
                continue
            x = int(round(p.column * (slot + self.spacing)))
            out.append((section, x, tops[p.band], sizes[p.section], heights[p.band]))
        return out

    def do_get_request_mode(self) -> Gtk.SizeRequestMode:
        return Gtk.SizeRequestMode.HEIGHT_FOR_WIDTH

    def do_measure(self, orientation, for_size):
        shown = [s for s in self.sections if s.get_visible()]
        if not shown:
            return 0, 0, -1, -1
        if orientation == Gtk.Orientation.HORIZONTAL:
            # Natural: as wide as the page allows (the column's clamp
            # gives a child no more than it asks for).
            minimum = max(s.measure(orientation, -1)[0] for s in shown)
            return minimum, max(minimum, MAX_CONTENT_WIDTH), -1, -1
        width = for_size
        if width < 0:
            width = max(s.measure(Gtk.Orientation.HORIZONTAL, -1)[1] for s in shown)
        blocks = self.layout(width)
        height = max((y + h for _, _, y, _, h in blocks), default=0)
        return height, height, -1, -1

    def do_size_allocate(self, width: int, height: int, _baseline: int) -> None:
        for section, x, y, w, h in self.layout(width):
            rect = Gdk.Rectangle()
            rect.x, rect.y, rect.width, rect.height = x, y, w, h
            section.size_allocate(rect, -1)

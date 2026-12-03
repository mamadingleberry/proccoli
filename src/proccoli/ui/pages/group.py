"""A sidebar group's page (GPUs, Drives, Network, Batteries): the
Overview's cards for the group's devices, side by side to compare them,
in one section named like the group, and, where adding up means
something, the group's total in its header: the machine's download and
upload, all drives' reads and writes. Percentages (GPU usage) are never
added up.

The group's sidebar entry shows the count of devices, the total where
there is one, and the first device's chart.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional, Sequence

from mamadingleberry_app.core.units import Base
from ..page import ResourcePage, SidebarSummary
from ..sections import TOTALS, SectionSpec, total_text
from ..sidebar_groups import GroupSpec, count_text
from .overview import OverviewPage


@dataclass
class MemberMeter:
    """One device's chart under its collapsed group."""
    page_id: str
    summary: SidebarSummary
    fraction: Optional[float]     # its bar (None: no percentage, no bar)
    color: Optional[int]          # its sidebar entry's color
    text: str                     # hover text
    name: str                     # shown above it

    def shows(self, graph: bool) -> bool:
        """Whether it has something to draw: a graph needs a line, a bar a
        percentage."""
        return bool(self.summary.series) if graph else self.fraction is not None


def meter_fraction(summary) -> Optional[float]:
    """How full a device's bar is (0–1): its usage, a percentage. A device
    without one (a network connection: two speeds, no "full") gets no bar:
    a bar would mean nothing there. None when there's nothing to show."""
    if summary is None or summary.usage is None:
        return None
    return max(0.0, min(1.0, summary.usage / 100))


class GroupPage(OverviewPage):
    def __init__(self, spec: GroupSpec, settings, navigate: Callable[[str], None],
                 profile=None) -> None:
        super().__init__(settings, navigate, profile=profile, page_id=spec.page_id,
                         kind=spec.kind, title=spec.title, icon=spec.icon)
        self.spec = spec
        self.sort_name = ""                 # before its devices, which have names
        self.members: list[ResourcePage] = []
        self.member_colors: dict[str, Optional[int]] = {}
        self._member_handlers: list[tuple] = []
        self.total = ""

    @property
    def is_group(self) -> bool:
        return True

    def sections_for(self, entries):
        """One section, named like the group: its devices are all alike."""
        return [(SectionSpec(self.spec.page_id, self.spec.title), list(entries))] \
            if entries else []

    def sync(self, entries: Sequence[tuple[ResourcePage, Optional[int]]]) -> None:
        """The group's devices ``(page, color index)``, in sidebar order."""
        self._forget_members()
        self.members = [page for page, _ in entries]
        self.member_colors = {page.page_id: color for page, color in entries}
        for page in self.members:
            self._member_handlers.append(
                (page, page.connect("summary-changed", lambda *_: self._member_changed())))
        self.description = count_text(self.spec, len(self.members))
        super().sync(entries)
        self._member_changed()

    def _member_changed(self) -> None:
        fields = TOTALS.get(self.spec.kind)
        if fields:
            base = Base(self.settings.get("base")) if self.settings is not None else Base.DECIMAL
            snapshots = [getattr(getattr(p, "monitor", None), "latest", None) for p in self.members]
            self.total = total_text([s for s in snapshots if s is not None], fields, base)
        self.summary_changed()

    def sidebar_summary(self) -> Optional[SidebarSummary]:
        """The total (where there is one) and a graph with every device's
        main line, each in its device's color: the whole group, never one
        device standing for it. No usage: a group has no one percentage."""
        series, entries, scales, unit = [], [], set(), ""
        for page in self.members:
            summary = page.sidebar_summary()
            if summary is None or not summary.series:
                continue
            series.append(summary.series[0])
            entries.append(self.member_colors.get(page.page_id))
            scales.add(summary.max_value)
            unit = unit or summary.max_unit
        # One fixed scale when the devices share it (percentages); else
        # scaled to the data.
        max_value = scales.pop() if len(scales) == 1 else None
        return SidebarSummary(usage=None, usage_text=self.total, series=series,
                              series_entries=entries, max_value=max_value,
                              max_unit=unit if max_value is not None else "")

    def member_meters(self) -> list[MemberMeter]:
        """Each device's chart for a collapsed group, in the group's order.
        The name is the device's own (its description: "Demo Intel
        Graphics"), since every device of a kind has the same title
        ("GPU")."""
        out = []
        for page in self.members:
            summary = page.sidebar_summary()
            if summary is None:
                continue
            out.append(MemberMeter(
                page_id=page.page_id, summary=summary, fraction=meter_fraction(summary),
                color=self.member_colors.get(page.page_id),
                text=f"{page.title}: {page.description}\n{summary.text()}".strip(),
                name=page.description or page.title))
        return out

    def _forget_members(self) -> None:
        for page, handler in self._member_handlers:
            page.disconnect(handler)
        self._member_handlers = []

    def shutdown(self) -> None:
        self._forget_members()
        super().shutdown()

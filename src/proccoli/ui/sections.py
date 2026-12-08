"""Which section a page's cards and graphs go in.

The Overview and the sidebar groups' pages show their cards in sections:
blocks with a title (the library's ``ui.widgets.section``), so related devices read as
one group: the processor, memory and battery as *System*, then *Graphics*,
*Storage* and *Network*. Device pages and the GPU Details tabs put their
graphs in sections too, each page naming its own.

Sections come in the order their first member does, and members keep
their order, so a user who moves an entry in the sidebar moves its card
within its section, or its section with it.

Where adding up means something, a section's header shows its total: all
drives' reads and writes, the machine's download and upload. Percentages
(GPU usage) are never added up.

Display-free: unit-tested without GTK.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, Sequence, TypeVar

from mamadingleberry_app.core.units import Base, format_reading
from .page import PageKind

T = TypeVar("T")


@dataclass(frozen=True)
class SectionSpec:
    """A section: ``key`` (stable, for tests and lookups) and ``title``."""
    key: str
    title: str


SYSTEM = SectionSpec("system", "System")
GRAPHICS = SectionSpec("graphics", "Graphics")
STORAGE = SectionSpec("storage", "Storage")
NETWORK = SectionSpec("network", "Network")
DEMO = SectionSpec("demo", "Demo Devices")
OTHER = SectionSpec("other", "Other")

SECTION_OF_KIND = {
    PageKind.CPU: SYSTEM,
    PageKind.MEMORY: SYSTEM,
    PageKind.BATTERY: SYSTEM,
    PageKind.GPU: GRAPHICS,
    PageKind.DRIVE: STORAGE,
    PageKind.NETWORK: NETWORK,
    PageKind.BLUETOOTH: NETWORK,
    PageKind.DEMO: DEMO,
}

# What a section of one kind adds up: (snapshot field, label) pairs.
TOTALS = {
    PageKind.NETWORK: (("rx_bps", "↓"), ("tx_bps", "↑")),
    PageKind.DRIVE: (("read_bps", "Read"), ("write_bps", "Write")),
}


def section_for(kind) -> SectionSpec:
    """The Overview section of a page of ``kind``; ``OTHER`` for kinds
    that have none."""
    try:
        return SECTION_OF_KIND.get(PageKind(kind), OTHER)
    except ValueError:
        return OTHER


def sections_of(items: Iterable[T], kind_of: Callable[[T], object]
                ) -> list[tuple[SectionSpec, list[T]]]:
    """``items`` split into sections by ``section_for(kind_of(item))``:
    sections in the order of their first item, items in their own order."""
    out: dict[SectionSpec, list[T]] = {}
    for item in items:
        out.setdefault(section_for(kind_of(item)), []).append(item)
    return list(out.items())


def total_text(snapshots: Sequence, fields, base: Base = Base.DECIMAL) -> str:
    """ "↓ 1.2 MB/s · ↑ 30 kB/s": each field summed over the snapshots
    that have it; "" when none do."""
    parts = []
    for name, label in fields:
        values = [getattr(s, name) for s in snapshots if getattr(s, name, None) is not None]
        if values:
            parts.append(f"{label} {format_reading(sum(values), 'B/s', base)}")
    return " · ".join(parts)


def totals_for(kinds: Iterable[object]):
    """The fields a section of pages of ``kinds`` adds up, or None: only a
    section of one kind that has totals (drives, network connections)."""
    distinct = set()
    for kind in kinds:
        try:
            distinct.add(PageKind(kind))
        except ValueError:
            return None
    if len(distinct) != 1:
        return None
    return TOTALS.get(distinct.pop())

"""Hover crosshair arithmetic for graphs (ported from the Intel
Details tab's ``GraphView._draw_hover()``).

Pure, so it's unit-tested without a display. A graph holds ``capacity``
points across its plot, newest at the right edge; ``n`` of them are
filled so far. The pointer picks the nearest point.
"""

from __future__ import annotations

from enum import Enum
from typing import NamedTuple, Optional, Sequence

from .axes import format_span


class HoverPoint(NamedTuple):
    index: int     # into the series' values (0 = oldest held)
    back: int      # points before the newest (0 = now)
    x: float       # the point's x in the plot, snapped to it


def hover_point(pointer_x: float, plot_w: float, capacity: int, n: int) -> Optional[HoverPoint]:
    """The point under ``pointer_x`` (plot coordinates, clamped to the
    plot), or None when there's no data there."""
    if capacity < 2 or n <= 0 or plot_w <= 0:
        return None
    step = plot_w / (capacity - 1)
    x = min(max(pointer_x, 0.0), plot_w)
    back = round((plot_w - x) / step)
    index = n - 1 - back
    if index < 0:
        return None
    return HoverPoint(index, back, plot_w - back * step)


def ago_text(back: int, capacity: int, span_s: Optional[float]) -> str:
    """"now", "12 s ago", "1.5 min ago": the time of a point ``back``
    points before the newest, when the full width is ``span_s``."""
    if back <= 0:
        return "now"
    if not span_s or capacity < 2:
        return f"{back} samples ago"
    return f"{format_span(back * span_s / (capacity - 1))} ago"


# -- stretches with no data -------------------------------------------------

class NoDataStyle(str, Enum):
    """How a graph marks a stretch with no data (``no-data-style``)."""
    STRIPED = "striped"      # gray and light gray diagonal stripes, no text
    LABELLED = "labelled"    # a dotted bar labelled "No Data (from … ago)"
    HIDDEN = "hidden"        # not marked

#
# A graph's plot has ``capacity`` slots, oldest (0) to newest
# (``capacity - 1``) at the right edge. A slot has no data when no shown
# line has a value there: before the history starts, while Proccoli wasn't
# running, or where every reading is missing.

def no_data_runs(values: Sequence[Sequence[Optional[float]]], capacity: int
                 ) -> list[tuple[int, int]]:
    """``(first, last)`` slots of each stretch with no data, for lines of
    ``values`` (each oldest first, its newest at the right edge)."""
    if capacity < 2:
        return []
    empty = [True] * capacity
    for line in values:
        offset = capacity - len(line)
        for i, v in enumerate(line):
            if v is not None and 0 <= offset + i < capacity:
                empty[offset + i] = False
    runs: list[tuple[int, int]] = []
    start = None
    for k, gap in enumerate(empty):
        if gap and start is None:
            start = k
        elif not gap and start is not None:
            runs.append((start, k - 1))
            start = None
    if start is not None:
        runs.append((start, capacity - 1))
    return runs


def run_at(runs: Sequence[tuple[int, int]], slot: int) -> Optional[tuple[int, int]]:
    """The run holding ``slot``, or None."""
    return next((r for r in runs if r[0] <= slot <= r[1]), None)


# (seconds per unit, its name): the largest that keeps the older end at
# two or more, so "from 90 - 30 seconds ago", "from 5 - 2 minutes ago".
_UNITS = ((86400, "day"), (3600, "hour"), (60, "minute"), (1, "second"))


def ago_range(older_s: float, newer_s: float) -> str:
    """ "from 30 - 15 seconds ago": a stretch from ``older_s`` to
    ``newer_s`` seconds before now, in the unit that suits the older end."""
    older_s, newer_s = max(0.0, older_s), max(0.0, newer_s)
    size, name = next(((s, n) for s, n in _UNITS if older_s >= 2 * s), (1, "second"))
    older, newer = round(older_s / size), round(newer_s / size)
    return f"from {older} - {newer} {name}{'' if older == 1 else 's'} ago"


def no_data_text(run: tuple[int, int], capacity: int, span_s: Optional[float]) -> str:
    """ "No Data (from 30 - 15 seconds ago)": the stretch of slots ``run``
    when the plot's width is ``span_s`` seconds (in samples without it)."""
    first, last = run
    older_back, newer_back = capacity - 1 - first, capacity - 1 - last
    if not span_s or capacity < 2:
        return f"No Data (from {older_back} - {newer_back} samples ago)"
    per = span_s / (capacity - 1)
    return f"No Data ({ago_range(older_back * per, newer_back * per)})"


def run_span(run: tuple[int, int], capacity: int, width: float) -> tuple[float, float]:
    """``(x0, x1)`` of a run on a plot ``width`` wide: from half a slot
    before its first to half a slot after its last, clamped to the plot,
    so it meets the lines on either side."""
    step = width / (capacity - 1)
    x0 = width - (capacity - 1 - run[0]) * step - step / 2
    x1 = width - (capacity - 1 - run[1]) * step + step / 2
    return max(0.0, x0), min(width, x1)


def box_origin(x: float, box_w: float, box_h: float, width: float, height: float,
               top: float, gap: float = 12) -> tuple[float, float]:
    """Where the tooltip box goes: right of the crosshair, or left of it
    when it wouldn't fit; near the top, inside the widget if it can be."""
    bx = x + gap if x + gap + box_w <= width else x - gap - box_w
    return max(0.0, bx), max(0.0, min(top + 4, height - box_h))

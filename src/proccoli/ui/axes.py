"""Axis ticks and labels for percentage graphs.

Pure arithmetic and formatting, so it's unit-tested without a display.
The y axis runs 0–100 %; the x axis is time, oldest on the left, "now" on
the right.
"""

from __future__ import annotations

from typing import Optional

PERCENT_STEPS = (0, 25, 50, 75, 100)


def percent_ticks(plot_height: float, label_height: float) -> list[tuple[float, Optional[str]]]:
    """``(value, label or None)`` for 0, 25, 50, 75 and 100 %. Every tick
    gets a mark; labels go on as many as fit without overlapping (always 0
    and 100 %)."""
    labelled = {0, 50, 100}
    if plot_height >= 5 * label_height:
        labelled = set(PERCENT_STEPS)
    elif plot_height < 3 * label_height:
        labelled = {0, 100}
    return [(v, f"{v} %" if v in labelled else None) for v in PERCENT_STEPS]


DAY_S = 86400


def span_unit(span_s: float) -> str:
    """One unit for a whole axis: "s" up to 2 minutes, "min" up to 2 hours,
    "h" up to 2 days, else "d" (so labels never mix "1 min" with "48 s")."""
    return ("s" if span_s <= 120 else "min" if span_s <= 7200
            else "h" if span_s <= 2 * DAY_S else "d")


def format_span(seconds: float, unit: str = "") -> str:
    """"45 s", "2 min", "1.5 min", "1 h", "3 d"; ``unit`` forces one."""
    seconds = max(0.0, seconds)
    unit = unit or ("s" if seconds < 60 else "min" if seconds < 3600
                    else "h" if seconds < 2 * DAY_S else "d")
    if unit == "s":
        return f"{seconds:.0f} s"
    if unit == "min":
        return f"{seconds / 60:.3g} min"
    if unit == "h":
        return f"{seconds / 3600:.3g} h"
    return f"{seconds / DAY_S:.3g} d"


# Round tick steps, seconds.
NICE_STEPS = (1, 2, 5, 10, 15, 20, 30, 60, 120, 300, 600, 900, 1200, 1800, 3600,
              7200, 10800, 21600, 43200, 86400, 2 * 86400, 7 * 86400)    # days


def nice_step(span_s: float, max_ticks: int) -> float:
    """The smallest round step giving at most ``max_ticks`` intervals."""
    for step in NICE_STEPS:
        if span_s / step <= max_ticks:
            return float(step)
    return float(NICE_STEPS[-1])


def time_ticks(span_s: float, plot_width: float,
               min_label_width: float = 56) -> list[tuple[float, str]]:
    """``(x fraction 0..1 from the left, label)``, oldest first: round
    steps back from "now" (at the right edge), as many as fit
    ``min_label_width`` apart, all in one unit."""
    if span_s <= 0 or plot_width <= 0:
        return [(1.0, "now")]
    fit = max(1, min(6, int(plot_width // min_label_width)))
    step = nice_step(span_s, fit)
    unit = span_unit(span_s)
    ticks = []
    k = int(span_s // step + 1e-9)
    for i in range(k, -1, -1):
        ago = i * step
        ticks.append((1 - ago / span_s, "now" if i == 0 else format_span(ago, unit)))
    return ticks


def is_percent_graph(units: list[str], max_value: Optional[float]) -> bool:
    """Axes are for graphs of percentages on a fixed 0–100 scale."""
    return bool(units) and all(u == "%" for u in units) and max_value == 100.0


def value_divisions(plot_height: float, label_height: float) -> int:
    """Grid intervals on a value (non-percentage) axis: 4, 2 or 1, as
    many as fit without crowding their labels."""
    for d in (4, 2):
        if plot_height / d >= max(label_height * 1.6, 24):
            return d
    return 1


def value_ticks(y_max: float, plot_height: float, label_height: float) -> list[float]:
    """Tick values from 0 to ``y_max``, bottom first."""
    d = value_divisions(plot_height, label_height)
    return [y_max * i / d for i in range(d + 1)]


class AxisGutter:
    """One y-axis label width shared by several graphs, so their plots
    line up in a column whatever their units (was the Intel
    Details tab's ``AxisGroup``). Graphs ``report()`` the width they need;
    when the widest grows, ``redraw(graph)`` runs for every graph, once,
    through ``schedule`` (``GLib.idle_add`` in the app)."""

    def __init__(self, schedule=None, redraw=None) -> None:
        self._widths: dict[int, tuple[object, float]] = {}
        self._schedule = schedule
        self._redraw = redraw or (lambda graph: graph.queue_draw())
        self._pending = False

    @property
    def width(self) -> float:
        return max((w for _g, w in self._widths.values()), default=0.0)

    def report(self, graph, width: float) -> bool:
        """Record ``graph``'s own width; True if the shared width grew."""
        before = self.width
        self._widths[id(graph)] = (graph, width)
        grew = self.width > before
        if grew and before and self._schedule is not None and not self._pending:
            self._pending = True
            self._schedule(self._redraw_all)
        return grew

    def forget(self, graph) -> None:
        self._widths.pop(id(graph), None)

    def _redraw_all(self) -> bool:
        self._pending = False
        for graph, _w in list(self._widths.values()):
            self._redraw(graph)
        return False


# A network graph's top without a known link speed: 1, 10 and 100 Mb/s,
# then 1, 10, 100 Gb/s, in bytes per second.
NETWORK_STEPS = tuple(10 ** e * 1_000_000 / 8 for e in range(6))


def network_top(link_mbps: Optional[float], peak_bps: float) -> float:
    """The top of a network graph, in bytes per second: the link's speed
    when it's known (wired: the negotiated speed; Wi-Fi: the current
    bitrate), so the same traffic looks the same from minute to minute and
    from one connection to another; otherwise the smallest step that holds
    the peak. Traffic above a stated link speed (a virtual or bonded
    link) still fits: the step above it is used."""
    top = link_mbps * 1_000_000 / 8 if link_mbps and link_mbps > 0 else 0.0
    if top and peak_bps <= top:
        return top
    return next((s for s in NETWORK_STEPS if s >= peak_bps and s >= top), NETWORK_STEPS[-1]
                if peak_bps <= NETWORK_STEPS[-1] else peak_bps)


class PaneAxes:
    """How a chart on a pane shows its axes: with *Show Graph Axes*, for a
    percentage graph or one with an ``axis_format``; as many labelled value
    ticks as fit; the grid when *Show Graph Grids* says so."""

    grid = True

    def has_axes(self, show_axes: bool, percent: bool, formatted: bool) -> bool:
        return show_axes and (percent or formatted)

    def ticks(self, percent: bool, axis_format, y_max: float, plot_h: float,
              label_h: float) -> list:
        """(fraction of the plot height from the bottom, label or None)."""
        if percent or axis_format is None:
            return [(v / 100.0, label) for v, label in percent_ticks(plot_h, label_h)]
        return [(v / y_max, axis_format(v)) for v in value_ticks(y_max, plot_h, label_h)]


class SidebarAxes(PaneAxes):
    """A sidebar chart's (and the Overview's in Lightweight Mode): never a
    grid (too small to read); the time axis whenever axes are on (network
    speeds too, which have no percentage scale); a value axis only where
    the graph has one, and then just its minimum and maximum."""

    grid = False

    def has_axes(self, show_axes: bool, percent: bool, formatted: bool) -> bool:
        return show_axes

    def ticks(self, percent: bool, axis_format, y_max: float, plot_h: float,
              label_h: float) -> list:
        if not (percent or axis_format is not None):
            return []
        if percent or axis_format is None:
            return [(0.0, "0 %"), (1.0, "100 %")]
        return [(0.0, axis_format(0.0)), (1.0, axis_format(y_max))]


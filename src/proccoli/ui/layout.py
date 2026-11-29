"""Sizing rules for graphs that fill the page.

A page's graphs are a group: they all get one height, shared out of the
page's height, within limits that work on landscape and portrait screens
alike:

- never shorter than ``min_height`` (below it, the page scrolls);
- never taller than ``max_height``, nor than ``max_ratio`` × their width,
  so a tall, narrow (portrait) window doesn't stretch them into towers;
  the narrowest graph's cap holds for the whole group;
- a legend under a graph (the per-CPU chart's) is added below it, not
  taken from it;
- two graphs side by side (a pair, like Video Encoder / Decoder) stack
  when either would be narrower than ``min_width``, or when the window is
  portrait;
- the page column is at most ``MAX_CONTENT_WIDTH`` wide.

The Overview's cards instead try to fill the height
they're given as a grid, each chart shorter than it is wide:
``plan_grid`` picks how many columns, and so how tall each chart is.
Cards come in sections (System, Network, Storage...), each a block with a
title: ``pack_sections`` places the blocks, small ones side by side, and
``plan_sections`` plans the grid around them.

Pure arithmetic, so it's unit-tested without a display.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, NamedTuple, Optional, Sequence

# Page graphs never get smaller than this: below it, the page scrolls.
MIN_GRAPH_HEIGHT = 120
# The page column never gets wider than this (Adw.Clamp).
MAX_CONTENT_WIDTH = 1600
CONTENT_TIGHTENING = 1200


@dataclass(frozen=True)
class GraphLimits:
    min_height: int = MIN_GRAPH_HEIGHT
    max_height: int = 560
    max_ratio: float = 0.5       # height / width
    min_width: int = 280         # narrower panes of a pair stack


LIMITS = GraphLimits()
# Ignore changes smaller than this, so rounding can't make layout oscillate.
HYSTERESIS = 2


def height_range(width: float, limits: GraphLimits = LIMITS) -> tuple[int, int]:
    """``(lowest, highest)`` height for a graph ``width`` wide."""
    lo = limits.min_height
    hi = min(limits.max_height, int(width * limits.max_ratio))
    return lo, max(lo, hi)


def group_height(viewport: float, fixed: float, row_widths: Sequence[float],
                 reserves: Sequence[float] = (), limits: GraphLimits = LIMITS) -> int:
    """The one height every graph on a page gets, so they look like a
    group and resize together: the rows (``row_widths``: each row's
    narrowest graph) share what ``viewport`` leaves after ``fixed`` pixels
    of everything else and ``reserves`` (a legend under a row's graph),
    never below the minimum (the page scrolls) and never above the
    narrowest row's cap (``height_range``), which then holds for all."""
    if not row_widths:
        return 0
    lo = limits.min_height
    hi = min(height_range(w, limits)[1] for w in row_widths)
    share = (viewport - fixed - sum(reserves)) / len(row_widths)
    return int(min(max(share, lo), hi))


def is_portrait(width: float, height: float) -> bool:
    return height > width


def stack_pair(pair_width: float, viewport_width: float, viewport_height: float,
               spacing: float = 12, limits: GraphLimits = LIMITS) -> bool:
    """Whether a pair of graphs ``pair_width`` wide in all should stack."""
    pane = (pair_width - spacing) / 2
    return pane < limits.min_width or is_portrait(viewport_width, viewport_height)


def count_rows(tops: Iterable[float], tolerance: float = 1.0) -> int:
    """Graphs side by side share a row: count distinct top edges."""
    return len(group_rows(list(tops), tolerance))


def group_rows(tops: Sequence[float], tolerance: float = 1.0) -> list[list[int]]:
    """Indices of ``tops`` grouped into rows (top to bottom): graphs side
    by side share a row."""
    rows: list[list[int]] = []
    last = None
    for i in sorted(range(len(tops)), key=lambda i: tops[i]):
        if last is None or tops[i] - last > tolerance:
            rows.append([])
            last = tops[i]
        rows[-1].append(i)
    return rows


def aspect_height(width: float, ratio: float, minimum: int, maximum: int) -> int:
    """Height for a graph ``width`` wide, keeping ``ratio`` (height/width)."""
    return int(min(max(width * ratio, minimum), maximum))


# The per-CPU chart's comfortable height: below it, the legend drops its
# values (shown on hover instead) to leave the chart more of the area.
COMFORT_GRAPH = 96


def use_compact_legend(area: int, full_legend: int, comfort: int = COMFORT_GRAPH) -> bool:
    """Whether a legend with values (``full_legend`` pixels, gap included)
    would leave the chart under ``comfort`` in ``area``. The area doesn't
    depend on the legend, so the answer can't flip back and forth."""
    return area - full_legend < comfort


def needs_update(current: int, target: int) -> bool:
    return abs(current - target) >= HYSTERESIS


# -- the Overview's grid of cards -----------------------------------

GRID_TARGET_RATIO = 0.5      # chart height / width the grid aims for
GRID_MAX_COLUMNS = 4
GRID_MIN_CHART = 80          # below it, the page scrolls
GRID_MAX_RATIO = 1.0         # a chart's height stays below this × its width
EMPTY_CELL_WEIGHT = 2.0      # how much an empty cell costs, against chart shape
UNFILLED_WEIGHT = 2.0        # how much leaving the area empty costs
OVERFLOW_PENALTY = 10.0      # any plan that fits beats any that doesn't


@dataclass(frozen=True)
class GridPlan:
    """``columns`` × ``rows`` cards, each chart ``chart_height`` tall."""
    columns: int
    rows: int
    chart_height: int

    def height(self, chrome_h: float, spacing: float) -> float:
        """The grid's total height."""
        return self.rows * (self.chart_height + chrome_h) + (self.rows - 1) * spacing


def card_width(width: float, columns: int, spacing: float) -> float:
    return (width - (columns - 1) * spacing) / columns


def max_chart_height(chart_w: float, max_ratio: float = GRID_MAX_RATIO) -> int:
    """The tallest chart allowed ``chart_w`` wide: strictly under
    ``max_ratio`` × its width."""
    return math.ceil(chart_w * max_ratio) - 1


def _grid_score(count: int, columns: int, rows: int, chart_w: float, chart_h: float,
                wanted_h: float, target_ratio: float, unfilled: float) -> float:
    shape = abs(math.log(max(chart_h, 1.0) / max(chart_w, 1.0) / target_ratio))
    empty = (columns * rows - count) / (columns * rows)
    score = shape + EMPTY_CELL_WEIGHT * empty + UNFILLED_WEIGHT * unfilled
    if wanted_h < chart_h:          # clamped to the minimum: doesn't fit
        score += OVERFLOW_PENALTY + (chart_h - wanted_h) / chart_h
    return score


def plan_grid(count: int, width: float, height: float, spacing: float = 12,
              chrome_w: float = 0, chrome_h: float = 0,
              max_columns: int = GRID_MAX_COLUMNS, min_width: float = LIMITS.min_width,
              min_chart: int = GRID_MIN_CHART,
              target_ratio: float = GRID_TARGET_RATIO,
              max_ratio: float = GRID_MAX_RATIO) -> GridPlan:
    """The grid of ``count`` cards that best fills ``width`` × ``height``:
    ``plan_sections`` with one section and nothing around it."""
    return plan_sections([count], width, height, spacing, chrome_w, chrome_h,
                         max_columns=max_columns, min_width=min_width, min_chart=min_chart,
                         target_ratio=target_ratio, max_ratio=max_ratio)


# -- sections: a page's cards in titled blocks ------------------------

@dataclass(frozen=True)
class SectionChrome:
    """What a section's block adds around its cards: ``width`` (its side
    padding and border), ``height`` (its header, top and bottom padding),
    and the ``spacing`` between blocks."""
    width: float = 0
    height: float = 0
    spacing: float = 12


NO_SECTION_CHROME = SectionChrome(0, 0, 0)


@dataclass(frozen=True)
class SectionPlace:
    """Where a section's block goes: in ``band`` (a row of blocks, top to
    bottom), from grid ``column``, ``span`` columns wide, holding ``rows``
    rows of cards."""
    section: int
    band: int
    column: int
    span: int
    rows: int


def pack_sections(counts: Sequence[int], columns: int) -> list[SectionPlace]:
    """Blocks for sections of ``counts`` cards in a ``columns``-wide grid,
    in order. A section with ``columns`` cards or more takes whole bands
    to itself; smaller ones sit side by side, each as wide as its cards,
    while the band has room (System's three cards, then Network, Storage
    and Graphics in one band of three). Empty sections get no block."""
    places: list[SectionPlace] = []
    band, used = 0, 0
    for index, count in enumerate(counts):
        if count <= 0:
            continue
        span = min(count, columns)
        if used and used + span > columns:
            band, used = band + 1, 0
        places.append(SectionPlace(index, band, used, span, math.ceil(count / span)))
        used += span
        if used >= columns:
            band, used = band + 1, 0
    return places


def band_rows(places: Sequence[SectionPlace]) -> list[int]:
    """Rows of cards in each band (its tallest block's)."""
    rows: list[int] = []
    for p in places:
        while len(rows) <= p.band:
            rows.append(0)
        rows[p.band] = max(rows[p.band], p.rows)
    return rows


def block_width(width: float, columns: int, span: int, spacing: float) -> float:
    """The width of a block ``span`` of ``columns`` grid columns wide,
    blocks ``spacing`` apart."""
    return card_width(width, columns, spacing) * span + spacing * (span - 1)


def section_card_width(width: float, columns: int, span: int, spacing: float,
                       section: SectionChrome) -> float:
    """A card's cell width in a block ``span`` columns wide: what the
    block leaves after its padding, shared by ``span`` cards ``spacing``
    apart."""
    inner = block_width(width, columns, span, section.spacing) - section.width
    return card_width(inner, span, spacing)


def plan_sections(counts: Sequence[int], width: float, height: float, spacing: float = 12,
                  chrome_w: float = 0, chrome_h: float = 0,
                  section: SectionChrome = NO_SECTION_CHROME,
                  max_columns: int = GRID_MAX_COLUMNS, min_width: float = LIMITS.min_width,
                  min_chart: int = GRID_MIN_CHART,
                  target_ratio: float = GRID_TARGET_RATIO,
                  max_ratio: float = GRID_MAX_RATIO) -> GridPlan:
    """The grid of cards, in sections of ``counts``, that best fills
    ``width`` × ``height``. Every card has the same chart height, so the
    sections read as one grid.

    Each card is a chart plus ``chrome_w`` × ``chrome_h`` of padding, title
    and labels; cards are ``spacing`` apart. Each section is a block
    (``section``: its padding and header) laid out by ``pack_sections``.
    Every column count from 1 to ``max_columns`` whose narrowest card is
    at least ``min_width`` wide (one column always qualifies) is tried,
    the card rows sharing the height equally.

    Charts *try* to fill the area but stay shorter than ``max_ratio``
    × their width, and never shorter than ``min_chart``: a plan that
    needs that doesn't fit, and loses to any that does. The winner fills
    the most of the area, with the chart shape nearest ``target_ratio``
    and the fewest empty cells. ``rows`` in the plan counts card rows
    over all the bands."""
    count = sum(c for c in counts if c > 0)
    if count <= 0:
        return GridPlan(0, 0, 0)
    best: Optional[tuple[float, GridPlan]] = None
    for columns in range(1, min(count, max_columns) + 1):
        places = pack_sections(counts, columns)
        cw = min(section_card_width(width, columns, p.span, spacing, section)
                 for p in places)
        if columns > 1 and cw < min_width:
            break
        bands = band_rows(places)
        rows = sum(bands)
        fixed = (sum((r - 1) * spacing + section.height for r in bands)
                 + (len(bands) - 1) * section.spacing)
        # Whole pixels: a FlowBox rounds its cells down, some by one more.
        chart_w = math.floor(cw) - chrome_w
        wanted = (height - fixed) / rows - chrome_h
        chart_h = max(min(int(wanted), max_chart_height(chart_w, max_ratio)), min_chart)
        used = rows * (chart_h + chrome_h) + fixed
        unfilled = max(0.0, 1 - used / height) if height > 0 else 0.0
        score = _grid_score(count, columns, rows, chart_w, chart_h, wanted,
                            target_ratio, unfilled)
        if best is None or score < best[0]:
            best = (score, GridPlan(columns, rows, chart_h))
    return best[1]


# -- the chart grid of the GPU Details tabs: columns chosen from the space given, spare height shared out by
# each chart's weight. ``widgets/chart_grid.py`` is the widget over this.

CHART_COLUMN_SPACING = 18
CHART_ROW_SPACING = 6
CHART_MIN_COLUMN_WIDTH = 300
# A graph taller than width / CHART_ASPECT is not more useful than a wider one.
CHART_ASPECT = 3.0
# Prefer fewer columns unless more of them are clearly better.
FEWER_COLUMNS_BIAS = 0.85


class GridItem(NamedTuple):
    min_h: int       # minimum height of the whole item at the column width
    floor: int       # minimum height of its graphs, together
    weight: float    # share of spare height its graphs get
    graphs: int = 1  # graphs in it (a section of cards holds several)


def split_columns(heights: Sequence[float], columns: int) -> list[list[int]]:
    """Split items (by index, kept in order) into at most ``columns``
    consecutive runs so that the tallest run is as short as possible."""
    n = len(heights)
    if columns <= 1 or n <= 1:
        return [list(range(n))]
    columns = min(columns, n)
    best = None
    # A handful of sections and columns: trying every set of cuts is cheap.
    for cuts in combinations(range(1, n), columns - 1):
        bounds = (0, *cuts, n)
        runs = [list(range(bounds[i], bounds[i + 1])) for i in range(columns)]
        tallest = max(sum(heights[i] for i in r) + CHART_ROW_SPACING * (len(r) - 1)
                      for r in runs)
        if best is None or tallest < best[0]:
            best = (tallest, runs)
    return best[1]


def column_min(items: Sequence[GridItem]) -> int:
    return sum(i.min_h for i in items) + CHART_ROW_SPACING * max(0, len(items) - 1)


def graph_cap(col_w: float, limits: GraphLimits = LIMITS) -> int:
    """The tallest a graph in a column ``col_w`` wide gets:
    on a portrait screen one column is narrow but very tall."""
    return min(limits.max_height, int(col_w * limits.max_ratio))


def extra_heights(items: Sequence[GridItem], height: int,
                  cap: Optional[int] = None) -> list[int]:
    """Spare height of a column, shared out by weight; with ``cap``, no
    graph grows past it (an item of several graphs, past ``cap`` each),
    and what it can't take goes to the others (any rest is left empty at
    the bottom)."""
    spare = max(0, height - column_min(items))
    room = [float("inf") if cap is None else max(0, cap * i.graphs - i.floor)
            for i in items]
    out = [0.0] * len(items)
    open_items = {k for k in range(len(items)) if room[k] > 0}
    while open_items and spare > 0.5:
        total = sum(items[k].weight for k in open_items) or 1.0
        give = {k: spare * items[k].weight / total for k in open_items}
        full = [k for k in open_items if out[k] + give[k] >= room[k]]
        if not full:
            for k in open_items:
                out[k] += give[k]
            spare = 0
            break
        for k in full:
            spare -= room[k] - out[k]
            out[k] = room[k]
            open_items.discard(k)
    result = [int(v) for v in out]
    if cap is None and result:
        result[-1] += max(0, height - column_min(items)) - sum(result)  # rounding
    return result


def layout_quality(columns: Sequence[Sequence[GridItem]], col_w: float,
                   height: int) -> float:
    """How good a layout is: the size of its smallest graph, where height
    beyond width / CHART_ASPECT does not count. Negative (minus the overflow in
    pixels) when it does not fit and the page would scroll."""
    overflow = max(column_min(c) for c in columns) - height
    if overflow > 0:
        return -float(overflow)
    best = float("inf")
    for col in columns:
        for item, extra in zip(col, extra_heights(col, height, graph_cap(col_w))):
            each = (item.floor + extra) / max(1, item.graphs)
            best = min(best, min(each, col_w / CHART_ASPECT))
    return best


def choose_columns(qualities: dict[int, float]) -> int:
    """Pick a column count from {columns: quality}."""
    top = max(qualities.values())
    for n in sorted(qualities):
        q = qualities[n]
        if q == top or (top > 0 and q >= top * FEWER_COLUMNS_BIAS):
            return n
    return min(qualities)

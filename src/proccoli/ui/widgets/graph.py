"""Resources-style graph: a rounded area plot of one or more series.

The look (rounded corners, tinted background, filled area under a line in
the accent color, optional grid) follows Resources' observable design; the
code is our own, with pixel-snapping and palette helpers ported from
intel_gpu_top_gui.

Stretches with no data to draw (before the history starts, while
Proccoli wasn't running, or where every shown line's reading is missing)
are marked as *No Data* chooses (``NoDataStyle``): gray and light gray
diagonal stripes (the default), a dotted bar labelled when there's room
("No Data (from 30 - 15 seconds ago)"), or not at all.

Two kinds: ``PaneGraph``, every chart on a pane (device pages, GPU
Details, the Overview's cards), and ``SidebarGraph``, the sidebar's small
charts (and the Overview's in Lightweight Mode, which are the same): no
grid, the time axis whenever axes are on (network graphs too), and a
value axis, when the graph has one, with only its minimum and maximum.
``Graph`` is what both draw with.
"""

from __future__ import annotations

import logging
import math
from enum import Enum
from typing import Callable, Optional, Sequence

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Adw, Gtk, Pango, PangoCairo  # noqa: E402

from mamadingleberry_app.core.history import Series  # noqa: E402
from mamadingleberry_app.core.units import format_reading, nice_ceiling  # noqa: E402,F401
from mamadingleberry_app.core.palette import (RGB, entry_colors, hex_to_rgb,  # noqa: E402,F401
                                              offline_rgba, secondary)
from mamadingleberry_app.ui.axes import (AxisGutter, PaneAxes, SidebarAxes, is_percent_graph,  # noqa: E402
                    time_ticks)
from mamadingleberry_app.ui.hover import NoDataStyle, no_data_runs, no_data_text, run_span  # noqa: E402
from .graph_hover import GraphHover  # noqa: E402
from mamadingleberry_app.ui.layout import aspect_height  # noqa: E402
from mamadingleberry_app.ui.theme import (DEFAULT_ACCENT, default_theme_colors,  # noqa: E402
                                          theme_of)

log = logging.getLogger(__name__)


class GraphStyle(str, Enum):
    NORMAL = "normal"   # page graphs
    SMALL = "small"     # sidebar meters and Overview cards


STYLE_METRICS = {
    # style: (min height, corner radius, line width)
    GraphStyle.NORMAL: (120, 8.0, 2.0),
    GraphStyle.SMALL: (36, 6.0, 1.5),
}


# -- pure helpers (unit-tested) ---------------------------------------------------

def snap_to_device(v: float, scale: float, line_dev_px: int = 1) -> float:
    """Position a line of ``line_dev_px`` device pixels on the pixel grid,
    so hairlines stay sharp at any (fractional) display scale."""
    d = round(v * scale)
    if line_dev_px % 2:
        d += 0.5
    return d / scale


def graph_runs(values: Sequence[Optional[float]], capacity: int, width: float,
               height: float, y_max: float) -> list[list[tuple[float, float]]]:
    """Map values to points, newest at the right edge, oldest scrolling off
    the left. ``None`` breaks the line, so the result is a list of runs."""
    if capacity < 2 or y_max <= 0 or not values:
        return []
    step = width / (capacity - 1)
    n = len(values)
    runs: list[list[tuple[float, float]]] = []
    run: list[tuple[float, float]] = []
    for i, v in enumerate(values):
        if v is None:
            if run:
                runs.append(run)
            run = []
            continue
        x = width - (n - 1 - i) * step
        frac = min(max(v / y_max, 0.0), 1.0)
        run.append((x, height - frac * height))
    if run:
        runs.append(run)
    return runs


def dither_pattern(rgba: tuple[float, float, float, float], scale: float):
    """A 2×2 checker of ``rgba`` and clear, one pattern pixel per device
    pixel at ``scale``, repeating."""
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2, 2)
    c = cairo.Context(surface)
    c.set_source_rgba(*rgba)
    c.rectangle(0, 0, 1, 1)
    c.rectangle(1, 1, 1, 1)
    c.fill()
    pattern = cairo.SurfacePattern(surface)
    pattern.set_extend(cairo.EXTEND_REPEAT)
    pattern.set_filter(cairo.FILTER_NEAREST)
    pattern.set_matrix(cairo.Matrix(xx=scale, yy=scale))   # user space → pattern pixels
    return pattern


# Gray and light gray: (light style, dark style); stripes of this many
# device pixels.
STRIPE_GRAYS = {False: ((0.70, 0.70, 0.70, 0.55), (0.88, 0.88, 0.88, 0.55)),
                True: ((0.32, 0.32, 0.32, 0.6), (0.44, 0.44, 0.44, 0.6))}
STRIPE_WIDTH = 4


def stripe_pattern(dark: bool, scale: float):
    """Diagonal stripes of gray and light gray, ``STRIPE_WIDTH`` device
    pixels each, repeating (the default *No Data* look)."""
    size = 2 * STRIPE_WIDTH
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(surface)
    for band, rgba in enumerate(STRIPE_GRAYS[dark]):
        c.set_source_rgba(*rgba)
        for x in range(size):
            for y in range(size):
                if ((x + y) // STRIPE_WIDTH) % 2 == band:
                    c.rectangle(x, y, 1, 1)
        c.fill()
    pattern = cairo.SurfacePattern(surface)
    pattern.set_extend(cairo.EXTEND_REPEAT)
    pattern.set_filter(cairo.FILTER_NEAREST)
    pattern.set_matrix(cairo.Matrix(xx=scale, yy=scale))   # user space → pattern pixels
    return pattern


def offline_color(widget=None) -> tuple[float, float, float, float]:
    """The dither color from ``widget``'s window theme (``Theme.
    offline_rgba``), or from the default palette without one."""
    theme = theme_of(widget)
    if theme is not None:
        return theme.offline_rgba()
    return offline_rgba(accent_rgb(), Adw.StyleManager.get_default().get_dark())


def auto_max(series: Sequence[Series], floor: float = 0.0,
             nice: Callable[[float], float] = None) -> float:
    """The automatic scale: the peak (at least ``floor``) rounded up by
    ``nice`` (default ``nice_ceiling``)."""
    peak = max((s.peak() or 0.0 for s in series), default=0.0)
    return (nice or nice_ceiling)(max(peak, floor))


def rounded_rect(cr, x, y, w, h, r) -> None:
    r = min(r, w / 2, h / 2)
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def accent_rgb() -> RGB:
    """The desktop's accent color (for widgets outside a themed window)."""
    sm = Adw.StyleManager.get_default()
    if hasattr(sm, "get_accent_color_rgba"):  # libadwaita >= 1.6
        c = sm.get_accent_color_rgba()
        return (c.red, c.green, c.blue)
    return DEFAULT_ACCENT


def entry_rgb(index: int, series: int, widget=None) -> RGB:
    """A sidebar entry's color (``Theme.entry_rgb()``), or the default
    palette's without a theme."""
    theme = theme_of(widget)
    if theme is not None:
        return theme.entry_rgb(index, series)
    dark = Adw.StyleManager.get_default().get_dark()
    color = entry_colors(default_theme_colors(dark, accent_rgb()), index + 1)[index]
    return secondary(color, dark) if series else color


def series_rgb(index: int, widget=None) -> RGB:
    """Color of the index-th series: from the theme of ``widget``'s
    window, or the default palette (accent first) without one."""
    theme = theme_of(widget)
    if theme is not None:
        return theme.series_rgb(index)
    colors = default_theme_colors(Adw.StyleManager.get_default().get_dark(), accent_rgb())
    return colors[index % len(colors)]


# -- widget ---------------------------------------------------------------------------

class Graph(Gtk.DrawingArea):
    """Plots ``Series`` objects against a fixed or automatic maximum.

    ``max_value=None`` scales to the data (rounded up to a nice value);
    ``min_max`` keeps automatic scaling from zooming into noise.
    """

    GRID_ROWS = 4
    AXES = PaneAxes()        # how this kind of graph shows its axes and grid

    def __init__(self, style: GraphStyle = GraphStyle.NORMAL,
                 max_value: Optional[float] = 100.0, min_max: float = 0.0) -> None:
        super().__init__()
        self.style = GraphStyle(style)
        self.max_value = max_value
        self.min_max = min_max
        self.show_grid = False
        self.no_data_style = NoDataStyle.STRIPED
        self.show_axes = False
        self.time_span_s: Optional[float] = None
        self.series: list[Series] = []
        self.colors: list[Optional[RGB]] = []
        self.aspect: Optional[tuple[float, int, int]] = None
        # A sidebar entry's color index (all series in that color), or None.
        self.entry_index: Optional[int] = None
        # On a device page: its entry's index, so the page's colors start at
        # the color its sidebar entry has.
        self.entry_base: Optional[int] = None
        # Palette slot of the first series; 1 skips the accent color (for a
        # graph that sits next to another, like Write next to Read).
        self.color_offset = 0
        # A sidebar entry's color per series (a group's graph: a line per
        # device, each in its device's color); None where there's none.
        self.series_entries: list[Optional[int]] = []
        # Many lines in one graph (the per-CPU chart): no fill, which
        # would muddy them; a distinct color each (entry_colors makes as
        # many as needed); lines the legend switched off.
        self.fill = True
        self.distinct = False
        self.hidden: set[int] = set()
        # Value axes: a label for a tick value turns axes on for a
        # graph that isn't a percentage (MHz, W, ...); a shared gutter lines
        # up the plots of several graphs.
        self.axis_format: Optional[Callable[[float], str]] = None
        self.axis_gutter: Optional[AxisGutter] = None
        # Rounds the automatic maximum (default nice_ceiling); a graph whose
        # labels switch unit (MiB/s to GiB/s) rounds in the shown unit.
        self.nice_max: Optional[Callable[[float], float]] = None
        height, self.radius, self.line_width = STYLE_METRICS[self.style]
        self.set_content_height(height)
        self.set_hexpand(True)
        self.add_css_class("graph" if self.style == GraphStyle.NORMAL else "small-graph")
        # Colors come from the window's Theme, which redraws its graphs when
        # the palette or the light/dark style changes (ui/window.py).
        self.set_draw_func(self._draw)
        # Hover crosshair: each line's name and value at the pointer.
        self.readout = GraphHover(self, self.style == GraphStyle.NORMAL)

    # -- hover ------------------------------------------------------------

    @property
    def hover(self) -> bool:
        return self.readout.on

    def set_hover(self, on: bool,
                  value_format: Optional[Callable[[int, Optional[float]], str]] = None) -> None:
        """A crosshair at the pointer with every shown line's value there
        (on by default for page graphs and Overview cards). ``value_format(
        index, value)`` formats them; without it, by unit."""
        self.readout.set(on, value_format)

    def set_names(self, names: Sequence[str]) -> None:
        """The lines' names in the hover box (default: the series' names)."""
        self.readout.set_names(names)

    def format_for(self, index: int, value: Optional[float]) -> str:
        return self.readout.format_for(index, value)

    def hover_lines(self, plot_w: float) -> Optional[tuple]:
        """(point, [(index, text)], heading) under the pointer, or None."""
        return self.readout.lines(self._plot_x, plot_w)

    def offline_flags(self):
        """The shown series' offline flags (shared by a history's series),
        or None."""
        return next((s.offline for s in self.series if s.offline is not None), None)

    def capacity(self) -> int:
        """Slots across the plot: the shown lines' history size."""
        return max((s.capacity for i, s in enumerate(self.series) if i not in self.hidden),
                   default=0)

    def no_data_runs(self) -> list[tuple[int, int]]:
        """``(first, last)`` slots with nothing to draw (``hover.
        no_data_runs``); none when they aren't marked (``HIDDEN``) or the
        graph has no lines."""
        shown = [list(s.values) for i, s in enumerate(self.series) if i not in self.hidden]
        if self.no_data_style == NoDataStyle.HIDDEN or not shown:
            return []
        return no_data_runs(shown, self.capacity())

    def set_no_data_style(self, style) -> None:
        """How stretches with no data are marked (a ``NoDataStyle``)."""
        style = NoDataStyle(style)
        if style != self.no_data_style:
            self.no_data_style = style
            self.queue_draw()

    def set_series(self, series: Sequence[Series],
                   colors: Optional[Sequence[Optional[RGB]]] = None,
                   color_offset: int = 0,
                   entries: Optional[Sequence[Optional[int]]] = None) -> None:
        """``entries``: the sidebar entry whose color each series is drawn
        in (see ``series_entries``)."""
        if any(s is None for s in series):
            # A line its history doesn't have: skip it rather than
            # fail in every draw.
            log.warning("graph given a missing series; skipped")
            series = [s for s in series if s is not None]
        self.series = list(series)
        self.series_entries = list(entries) if entries else []
        self.colors = list(colors) if colors else []
        self.color_offset = color_offset
        self.queue_draw()

    def set_fill(self, fill: bool) -> None:
        """Shade the area under each line (on by default)."""
        if fill != self.fill:
            self.fill = fill
            self.queue_draw()

    def set_distinct_colors(self, distinct: bool) -> None:
        """A different color for every series, however many (palettes
        have only 6–8 colors, which would repeat)."""
        if distinct != self.distinct:
            self.distinct = distinct
            self.queue_draw()

    def set_series_shown(self, index: int, shown: bool) -> None:
        """Draw series ``index`` or leave it out (its legend item's toggle)."""
        if shown == (index not in self.hidden):
            return
        if shown:
            self.hidden.discard(index)
        else:
            self.hidden.add(index)
        self.queue_draw()

    def series_shown(self, index: int) -> bool:
        return index not in self.hidden

    def set_aspect(self, ratio: Optional[float], minimum: int = 32,
                   maximum: int = 400) -> None:
        """Height follows width (``ratio`` = height/width, within
        ``minimum``..``maximum``), e.g. for a grid of per-CPU graphs that
        should grow with the window. None: fixed content height."""
        self.aspect = (ratio, minimum, maximum) if ratio else None
        self.queue_resize()

    def do_get_request_mode(self) -> Gtk.SizeRequestMode:
        if getattr(self, "aspect", None):
            return Gtk.SizeRequestMode.HEIGHT_FOR_WIDTH
        return Gtk.SizeRequestMode.CONSTANT_SIZE

    def do_measure(self, orientation, for_size):
        # As GtkDrawingArea does (content size), plus the aspect mode; no
        # baselines (-1).
        aspect = getattr(self, "aspect", None)
        if orientation == Gtk.Orientation.HORIZONTAL:
            w = self.get_content_width()
            return w, w, -1, -1
        if aspect is None:
            h = self.get_content_height()
            return h, h, -1, -1
        ratio, minimum, maximum = aspect
        if for_size < 0:
            return minimum, minimum, -1, -1
        # Also the minimum: a scrolled page gives its content only its
        # minimum height once it's taller than the window.
        h = aspect_height(for_size, ratio, minimum, maximum)
        return h, h, -1, -1

    def set_max(self, max_value: Optional[float]) -> None:
        self.max_value = max_value
        self.queue_draw()

    def set_show_grid(self, show: bool) -> None:
        show = show and self.AXES.grid
        if show != self.show_grid:
            self.show_grid = show
            self.queue_draw()

    def y_max(self) -> float:
        if self.max_value is not None:
            return self.max_value
        return auto_max(self.series, self.min_max, self.nice_max)

    def set_entry_base(self, index: Optional[int]) -> None:
        """Start this graph's colors at sidebar entry ``index``'s color."""
        if index != self.entry_base:
            self.entry_base = index
            self.queue_draw()

    def set_entry_color(self, index: Optional[int]) -> None:
        """Draw in the color of sidebar entry ``index`` (series after the
        first in its secondary shade); None: the palette's series colors."""
        if index != self.entry_index:
            self.entry_index = index
            self.queue_draw()

    def color_for(self, index: int) -> RGB:
        if index < len(self.colors) and self.colors[index] is not None:
            return self.colors[index]
        if index < len(self.series_entries) and self.series_entries[index] is not None:
            return entry_rgb(self.series_entries[index], 0, self)
        if self.entry_index is not None:
            return entry_rgb(self.entry_index, index, self)
        if self.distinct:
            return entry_rgb((self.entry_base or 0) + self.color_offset + index, 0, self)
        if self.entry_base is not None:
            return entry_rgb(self.entry_base + self.color_offset + index, 0, self)
        return series_rgb(index + self.color_offset, self)

    def _device_scale(self) -> float:
        native = self.get_native()
        surface = native.get_surface() if native is not None else None
        if surface is not None and hasattr(surface, "get_scale"):  # GTK >= 4.12
            return surface.get_scale() or 1.0
        return float(self.get_scale_factor() or 1)

    # -- axes -----------------------------------------------------

    def set_show_axes(self, show: bool) -> None:
        """Axis labels and ticks, for percentage graphs only."""
        if show != self.show_axes:
            self.show_axes = show
            self.queue_draw()

    def set_time_span(self, seconds: Optional[float]) -> None:
        """How much time the full width shows (history length × interval)."""
        if seconds != self.time_span_s:
            self.time_span_s = seconds
            self.queue_draw()

    def is_percent(self) -> bool:
        return is_percent_graph([s.unit for s in self.series], self.max_value)

    def has_axes(self) -> bool:
        """Whether axes are drawn, as this kind of graph's ``AXES`` decides."""
        return self.AXES.has_axes(self.show_axes, self.is_percent(),
                                  self.axis_format is not None)

    def set_axis_format(self, fmt: Optional[Callable[[float], str]],
                        gutter: Optional[AxisGutter] = None) -> None:
        """Label a value axis with ``fmt(value)`` (a graph that isn't a
        percentage); ``gutter`` shares the label width with other graphs."""
        self.axis_format = fmt
        self.axis_gutter = gutter
        self.queue_draw()

    def y_tick_labels(self, plot_h: float, label_h: float) -> list[tuple[float, Optional[str]]]:
        """(fraction of the plot height from the bottom, label or None)."""
        return self.AXES.ticks(self.is_percent(), self.axis_format, self.y_max(),
                               plot_h, label_h)

    def _draw_no_data_label(self, cr, run, capacity, x0: float, x1: float,
                            height: float, fg) -> None:
        """The overlay's label, centred in it: the whole "No Data (from …)"
        when it fits, else "No Data", else none."""
        pad = 6
        for text in (no_data_text(run, capacity, self.time_span_s), "No Data"):
            layout = self._layout(text)
            w, h = layout.get_pixel_size()
            if w + 4 * pad <= x1 - x0 and h + 2 * pad <= height:
                x, y = round(x0 + (x1 - x0 - w) / 2), round((height - h) / 2)
                # A pill behind the text, so it reads over the dither.
                dark = Adw.StyleManager.get_default().get_dark()
                cr.set_source_rgba(*((0.14, 0.14, 0.14) if dark else (1.0, 1.0, 1.0)), 0.9)
                rounded_rect(cr, x - pad, y - pad / 2, w + 2 * pad, h + pad, (h + pad) / 2)
                cr.fill()
                cr.set_source_rgba(fg.red, fg.green, fg.blue, 0.75)
                cr.move_to(x, y)
                PangoCairo.show_layout(cr, layout)
                return

    def _layout(self, text: str):
        layout = self.create_pango_layout(text)
        font = Pango.FontDescription.from_string(
            "Sans 7" if self.style == GraphStyle.SMALL else "Sans 8")
        layout.set_font_description(font)
        return layout

    def plot_rect(self, width: int, height: int) -> tuple[float, float, float, float]:
        """(x, y, w, h) of the plot inside the widget: the whole widget, or
        what's left beside the y labels (if any) and above the time labels."""
        if not self.has_axes():
            return 0.0, 0.0, float(width), float(height)
        label_w, label_h = self._layout("100 %").get_pixel_size()
        # The same plot height _draw_axes uses, so the same ticks.
        plot_h = max(1.0, height - label_h - self.TICK - label_h / 2)
        labels = [t for _f, t in self.y_tick_labels(plot_h, label_h) if t]
        if not self.is_percent():
            label_w = max((self._layout(t).get_pixel_size()[0] for t in labels), default=0)
        left = label_w + 2 * self.TICK if labels else 0.0
        if self.axis_gutter is not None:
            self.axis_gutter.report(self, left)
            left = max(left, self.axis_gutter.width)
        top = label_h / 2 if labels else 0.0       # room for the top label's lower half
        bottom = label_h + self.TICK
        return left, top, max(1.0, width - left), max(1.0, height - bottom - top)

    TICK = 4

    def _draw_axes(self, cr, fg, rect, hair) -> None:
        x0, y0, w, h = rect
        _, label_h = self._layout("0").get_pixel_size()
        cr.set_line_width(hair)
        cr.set_source_rgba(fg.red, fg.green, fg.blue, 0.45)
        ticks = self.y_tick_labels(h, label_h)
        for frac, _label in ticks:
            y = y0 + h - h * frac
            cr.move_to(x0 - self.TICK, y)
            cr.line_to(x0, y)
        span = self.time_span_s or 0.0
        xticks = time_ticks(span, w) if span else [(1.0, "now")]
        for frac, _label in xticks:
            x = x0 + w * frac
            cr.move_to(x, y0 + h)
            cr.line_to(x, y0 + h + self.TICK)
        cr.stroke()
        cr.set_source_rgba(fg.red, fg.green, fg.blue, 0.7)
        for frac, label in ticks:
            if label:
                layout = self._layout(label)
                lw, lh = layout.get_pixel_size()
                cr.move_to(x0 - self.TICK - 2 - lw, y0 + h - h * frac - lh / 2)
                PangoCairo.show_layout(cr, layout)
        for frac, label in xticks:
            layout = self._layout(label)
            lw, _ = layout.get_pixel_size()
            x = x0 + w * frac - lw / 2
            x = min(max(x, x0), x0 + w - lw)      # keep the end labels inside
            cr.move_to(x, y0 + h + self.TICK)
            PangoCairo.show_layout(cr, layout)

    def _draw(self, _area, cr, width: int, height: int) -> None:
        if width <= 2 or height <= 2:
            return
        rect = self.plot_rect(width, height)
        if rect[2] < 4 or rect[3] < 4:
            return
        self._plot_x = rect[0]
        if rect[:2] != (0.0, 0.0) or rect[2:] != (width, height):
            fg = self.get_color()
            scale = self._device_scale()
            hair = max(1, round(scale)) / scale
            self._draw_axes(cr, fg, rect, hair)
            cr.save()
            cr.translate(rect[0], rect[1])
            self._draw_plot(cr, rect[2], rect[3])
            cr.restore()
        else:
            self._draw_plot(cr, width, height)
        self.readout.draw(cr, rect, width, height, snap_to_device, rounded_rect)

    _plot_x = 0.0

    def _draw_plot(self, cr, width: float, height: float) -> None:
        fg = self.get_color()
        scale = self._device_scale()
        hair_dev = max(1, round(scale))
        hair = hair_dev / scale

        cr.save()
        rounded_rect(cr, 0, 0, width, height, self.radius)
        cr.clip()

        # Background tint, so an empty graph still reads as a graph.
        cr.set_source_rgba(fg.red, fg.green, fg.blue, 0.06)
        cr.paint()

        if self.show_grid:
            cr.set_line_width(hair)
            cr.set_source_rgba(fg.red, fg.green, fg.blue, 0.12)
            for i in range(1, self.GRID_ROWS):
                y = snap_to_device(height * i / self.GRID_ROWS, scale, hair_dev)
                cr.move_to(0, y)
                cr.line_to(width, y)
            columns = 6 if self.style == GraphStyle.NORMAL else 3
            for i in range(1, columns):
                x = snap_to_device(width * i / columns, scale, hair_dev)
                cr.move_to(x, 0)
                cr.line_to(x, height)
            cr.stroke()

        runs = self.no_data_runs()
        if runs:
            capacity = self.capacity()
            spans = [(run, run_span(run, capacity, width)) for run in runs]
            labelled = self.no_data_style == NoDataStyle.LABELLED
            cr.set_source(dither_pattern(offline_color(self), scale) if labelled
                          else stripe_pattern(Adw.StyleManager.get_default().get_dark(),
                                              scale))
            for _run, (x0, x1) in spans:
                x0, x1 = round(x0 * scale) / scale, round(x1 * scale) / scale
                cr.rectangle(x0, 0, x1 - x0, height)
            cr.fill()
            if labelled and self.style == GraphStyle.NORMAL:
                for run, (x0, x1) in spans:
                    self._draw_no_data_label(cr, run, capacity, x0, x1, height, fg)

        y_max = self.y_max()
        cr.set_line_width(self.line_width)
        cr.set_line_join(1)  # cairo.LINE_JOIN_ROUND
        for index, s in enumerate(self.series):
            if index in self.hidden:
                continue
            r, g, b = self.color_for(index)
            for run in graph_runs(list(s.values), s.capacity, width, height, y_max):
                if self.fill:                    # shaded area under the line
                    cr.move_to(run[0][0], height)
                    for x, y in run:
                        cr.line_to(x, y)
                    cr.line_to(run[-1][0], height)
                    cr.close_path()
                    cr.set_source_rgba(r, g, b, 0.22)
                    cr.fill()
                # The line itself.
                cr.move_to(*run[0])
                for p in run[1:]:
                    cr.line_to(*p)
                cr.set_source_rgb(r, g, b)
                cr.stroke()
        cr.restore()


class PaneGraph(Graph):
    """A chart on a pane (device pages, GPU Details, the Overview's cards):
    the grid when *Show Graph Grids* is on, and, with *Show Graph Axes*,
    the time axis and a value axis with as many labelled ticks as fit."""

    def __init__(self, max_value: Optional[float] = 100.0, min_max: float = 0.0) -> None:
        super().__init__(GraphStyle.NORMAL, max_value, min_max)


class SidebarGraph(Graph):
    """A sidebar chart, also the Overview's in Lightweight Mode: no grid,
    the time axis whenever axes are on, and a value axis only where the
    graph has one, with just its minimum and maximum (``SidebarAxes``)."""

    AXES = SidebarAxes()

    def __init__(self, max_value: Optional[float] = 100.0, min_max: float = 0.0) -> None:
        super().__init__(GraphStyle.SMALL, max_value, min_max)

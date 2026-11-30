"""Pictures of ``proccoli --watch``: its own screen (``watch.render``,
the lines it prints) drawn as a dark terminal with Pango, no display or
terminal needed. The devices, readings and processes are made up, as in
demo mode."""

from __future__ import annotations

import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))

import gi  # noqa: E402

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
import cairo  # noqa: E402
from gi.repository import Pango, PangoCairo  # noqa: E402

from proccoli.watch.render import render  # noqa: E402
from proccoli.watch.state import ProcessRow, WatchState  # noqa: E402

COLUMNS, ROWS = 92, 26
FONT = "Monospace 11"
PAD = 16
# A terminal's colors, light and dark: (background, text, dim text).
COLORS = {"dark": ((0.11, 0.12, 0.15), (0.88, 0.89, 0.91), (0.55, 0.57, 0.62)),
          "light": ((0.98, 0.98, 0.97), (0.13, 0.14, 0.16), (0.42, 0.44, 0.48))}

DEVICES = [
    {"id": "cpu", "name": "Processor", "description": "Demo 8-Core Processor"},
    {"id": "memory", "name": "Memory", "description": "16 GB"},
    {"id": "gpu-demo", "name": "GPU", "description": "Demo Intel Graphics"},
    {"id": "gpu-demo-amd", "name": "GPU", "description": "Demo AMD Radeon Graphics"},
    {"id": "disk-nvme0n1", "name": "Drive", "description": "Demo NVMe SSD 1 TB"},
    {"id": "net-eno1", "name": "Ethernet Connection", "description": "eno1"},
]


def reading(usage, detail, text=""):
    return SimpleNamespace(usage=usage, usage_text=text, detail_text=detail)


READINGS = {
    "cpu": reading(23.0, "2.1 GHz · 52 °C"),
    "memory": reading(41.0, "6.6 GB / 16.0 GB"),
    "gpu-demo": reading(68.0, "974 MHz"),
    "gpu-demo-amd": reading(23.0, "631 MHz · 44 °C · 1.6 GB / 8.9 GB"),
    "disk-nvme0n1": reading(4.0, "Read 2.4 MB/s · Write 310 kB/s"),
    "net-eno1": reading(None, "↓ 1.2 MB/s · ↑ 86 kB/s"),
}

PROCESSES = [
    ProcessRow("firefox", 4182, "you", 18.4, 1_400_000_000, 3.0),
    ProcessRow("gnome-shell", 2210, "you", 6.1, 410_000_000, 22.0),
    ProcessRow("code", 5120, "you", 4.8, 820_000_000, None),
    ProcessRow("proccoli", 1904, "you", 0.9, 74_000_000, None),
    ProcessRow("Xwayland", 2301, "you", 0.6, 96_000_000, 1.0),
    ProcessRow("systemd", 1, "root", 0.1, 14_000_000, None),
]


LOGS = [
    ("proccoli", "2026-11-30T09:12:04.118Z INFO proccoli.metrics: recording 10 devices"),
    ("proccoli", "2026-11-30T09:12:04.402Z INFO proccoli.core.history_store: "
                 "history: writing ~/.local/state/proccoli/history.sqlite3"),
    ("proccoli-gui", "2026-11-30T09:14:31.877Z INFO proccoli.app: started Proccoli 1.0.0"),
    ("proccoli-gui", "2026-11-30T09:14:32.010Z INFO proccoli.ui.window: following "
                     "your own recorder"),
    ("systemd", "Nov 30 09:12:03 Started proccoli.service - Proccoli's recorder."),
    ("proccoli", "2026-11-30T10:00:00.004Z INFO proccoli.core.history_store: "
                 "summarized 60 minutes"),
]


def watch_state(tab: str) -> WatchState:
    state = WatchState()
    state.set_devices(DEVICES)
    state.set_readings(READINGS)
    state.set_processes(PROCESSES)
    state.add_log_lines(LOGS)
    state.journal = True
    state.tab = tab
    return state


def _layout(cr) -> Pango.Layout:
    """A monospace layout on ``cr``, antialiased in gray (no colored
    fringes from subpixel rendering)."""
    options = cairo.FontOptions()
    options.set_antialias(cairo.ANTIALIAS_GRAY)
    options.set_hint_style(cairo.HINT_STYLE_SLIGHT)
    context = PangoCairo.create_context(cr)
    PangoCairo.context_set_font_options(context, options)
    layout = Pango.Layout.new(context)
    layout.set_font_description(Pango.FontDescription.from_string(FONT))
    return layout


def draw(lines, path: str, columns: int = COLUMNS, style: str = "dark") -> tuple[int, int]:
    """``render``'s lines as a PNG, each style as a terminal shows it;
    returns its size."""
    probe = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1)
    layout = _layout(cairo.Context(probe))
    layout.set_font_description(Pango.FontDescription.from_string(FONT))
    layout.set_text("M" * columns, -1)
    text_w, line_h = layout.get_pixel_size()
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, text_w + 2 * PAD,
                                 line_h * len(lines) + 2 * PAD)
    cr = cairo.Context(surface)
    layout = _layout(cr)
    BACKGROUND, FOREGROUND, DIM = COLORS[style]
    cr.set_source_rgb(*BACKGROUND)
    cr.paint()
    cell = text_w / columns
    for row, line in enumerate(lines):
        x, y = PAD, PAD + row * line_h
        for text, style in line:
            layout.set_text(text, -1)
            attrs = Pango.AttrList()
            if style in ("bold", "tab-active"):
                attrs.insert(Pango.attr_weight_new(Pango.Weight.BOLD))
            if style == "header":
                attrs.insert(Pango.attr_underline_new(Pango.Underline.SINGLE))
            layout.set_attributes(attrs)
            width = len(text) * cell
            if style == "tab-active":              # reverse video
                cr.set_source_rgb(*FOREGROUND)
                cr.rectangle(x, y, width, line_h)
                cr.fill()
                cr.set_source_rgb(*BACKGROUND)
            else:
                cr.set_source_rgb(*(DIM if style == "dim" else FOREGROUND))
            cr.move_to(x, y)
            PangoCairo.show_layout(cr, layout)
            x += width
    surface.write_to_png(path)
    return surface.get_width(), surface.get_height()


# A scene per tab, each in a light and a dark terminal.
TABS = {"watch-overview": "overview", "watch-processes": "processes", "watch-logs": "logs"}
SCENES = {f"{name}-{style}": (tab, style) for name, tab in TABS.items()
          for style in ("light", "dark")}


def doc_names() -> list[str]:
    return list(SCENES)


def shoot(name: str, outdir: str) -> bool:
    tab, style = SCENES[name]
    lines = render(watch_state(tab), COLUMNS, ROWS)
    path = os.path.join(outdir, f"{name}.png")
    draw(lines, path, style=style)
    print(f"ok   {name} ({COLUMNS}×{ROWS} characters)")
    return True


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    sys.exit(0 if all(shoot(n, out) for n in SCENES) else 1)

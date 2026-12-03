"""``proccoli --watch``'s screen, as arithmetic: ``render(state, width,
height)`` returns one line per screen row, each a list of ``(text,
style)`` pieces no wider than ``width`` in all. Styles are names the
terminal maps to its colors (or to nothing): ``normal``, ``dim``,
``bold``, ``tab``, ``tab-active``, ``header``, ``bar``, ``warning``,
``error``. Nothing is told by style alone: bars carry their percentage,
log lines their level.
"""

from __future__ import annotations

from itertools import islice
from typing import Optional

from mamadingleberry_app.core.units import format_bytes, format_percent
from .client import START_HINT
from .state import COLUMN_TITLES, COLUMNS, TAB_TITLES, TABS, WatchState

Piece = tuple[str, str]
Line = list[Piece]

ELLIPSIS = "…"
BAR_FULL, BAR_EMPTY, BAR_END = "━", " ", "│"
MAX_BAR = 40
# Each Processes column but the name: its width, and whether it's
# right-aligned. The name takes what's left, at least NAME_MIN.
COLUMN_WIDTHS = {"cpu": 7, "memory": 10, "gpu": 7, "pid": 8, "user": 12}
NUMERIC = {"cpu", "memory", "gpu", "pid"}
NAME_MIN = 12

HELP = {
    "overview": "Tab or 1-3 tabs · ↑↓ scroll · q quit",
    "processes": "s sort · S reverse · / filter · Esc clear · ↑↓ PgUp PgDn scroll · q quit",
    "logs": "f pause or follow · ↑↓ PgUp PgDn Home End scroll · q quit",
}


def fit(text: str, width: int) -> str:
    """``text`` cut to ``width`` with an ellipsis when it's longer."""
    if width <= 0:
        return ""
    if len(text) <= width:
        return text
    return text[:width - 1] + ELLIPSIS


def pad(text: str, width: int, right: bool = False) -> str:
    text = fit(text, width)
    return text.rjust(width) if right else text.ljust(width)


def bar(percent: float, width: int) -> tuple[str, str]:
    """The filled and empty parts of a bar ``width`` cells wide (without
    its end marks)."""
    width = max(0, width)
    filled = round(max(0.0, min(percent, 100.0)) / 100 * width)
    return BAR_FULL * filled, BAR_EMPTY * (width - filled)


def clip(line: Line, width: int) -> Line:
    """``line`` cut to ``width`` cells in all."""
    out, left = [], width
    for text, style in line:
        if left <= 0:
            break
        if len(text) > left:
            text = fit(text, left)
        out.append((text, style))
        left -= len(text)
    return out


def render(state: WatchState, width: int, height: int) -> list[Line]:
    """The whole screen: the tab bar, the tab's body, the help line."""
    if width < 1 or height < 1:
        return []
    body_height = max(0, height - 2)
    state.view_height = max(1, body_height - _body_header_rows(state))
    body = {"overview": overview, "processes": processes, "logs": logs}[state.tab](
        state, width, body_height)
    lines = [tab_bar(state, width)] + body[:body_height]
    lines += [[]] * (height - 1 - len(lines))
    lines.append(help_line(state, width))
    return [clip(line, width) for line in lines[:height]]


def _body_header_rows(state: WatchState) -> int:
    return 1 if state.tab in ("processes", "logs") else 0


def tab_bar(state: WatchState, width: int) -> Line:
    line: Line = []
    for n, tab in enumerate(TABS, 1):
        line.append((f" {n} {TAB_TITLES[tab]} ", "tab-active" if tab == state.tab else "tab"))
        line.append((" ", "normal"))
    return clip(line, width)


def help_line(state: WatchState, width: int) -> Line:
    if state.editing_filter:
        return [(fit(f"Filter: {state.filter}▏  Enter keeps it · Esc clears it", width), "bold")]
    return [(fit(HELP[state.tab], width), "dim")]


# -- Overview -------------------------------------------------------------------------

def overview(state: WatchState, width: int, height: int) -> list[Line]:
    if state.running is None:
        return [[("Looking for Proccoli's recorder…", "dim")]]
    if not state.running:
        return [[("Proccoli's recorder isn't running.", "bold")],
                [(f"Start it with: {START_HINT}", "normal")],
                [("This view picks it up as soon as it starts; "
                  "Processes and Logs work without it.", "dim")]]
    if not state.devices:
        return [[("The recorder found no devices.", "dim")]]
    out: list[Line] = []
    for d in state.devices:
        out += device_block(d, state.readings.get(d["id"]), width) + [[]]
    state.overview_rows = len(out)
    state.scroll["overview"] = min(state.scroll["overview"], state.max_scroll("overview"))
    start = state.scroll["overview"]
    return out[start:start + height]


def device_block(device: dict, snap, width: int) -> list[Line]:
    """A device as the full sidebar shows it: its name and description,
    then a bar for its percentage (none without one) and its readings."""
    name = device.get("name") or device["id"]
    title: Line = [(name, "bold")]
    if device.get("description"):
        title.append(("  " + device["description"], "dim"))
    failed = device.get("failed")
    if failed:
        return [title, [("  " + failed.get("message", "Can't read this device"), "bold")]]
    if snap is None:
        return [title, [("  Waiting for the first reading…", "dim")]]
    usage: Optional[float] = getattr(snap, "usage", None)
    usage_text = getattr(snap, "usage_text", "") or ""
    detail = getattr(snap, "detail_text", "") or ""
    if usage is None:
        words = "  ·  ".join(t for t in (usage_text if usage_text != "–" else "", detail) if t)
        return [title, [("  " + (words or "–"), "normal")]]
    label = usage_text if usage_text and usage_text != "–" else format_percent(usage)
    after = f" {label:>7}" + (f"  {detail}" if detail else "")
    bar_width = max(0, min(MAX_BAR, width - 4 - len(after)))
    if bar_width < 4:
        return [title, [("  " + after.lstrip(), "normal")]]
    full, empty = bar(usage, bar_width - 2)
    return [title, [("  " + BAR_END + full + empty + BAR_END + after, "normal")]]


# -- Processes ------------------------------------------------------------------------

def shown_columns(state: WatchState, width: int) -> list[str]:
    """The columns that fit, dropped from the right; GPU only when a
    GPU reports per-process use."""
    wanted = [c for c in COLUMNS
              if c != "gpu" or any(r.gpu is not None for r in state.processes)]
    columns = ["name"]
    used = NAME_MIN
    for c in wanted[1:]:
        if used + 1 + COLUMN_WIDTHS[c] > width:
            break
        columns.append(c)
        used += 1 + COLUMN_WIDTHS[c]
    return columns


def processes(state: WatchState, width: int, height: int) -> list[Line]:
    columns = shown_columns(state, width)
    name_width = max(1, width - sum(1 + COLUMN_WIDTHS[c] for c in columns[1:]))
    widths = {"name": name_width, **COLUMN_WIDTHS}

    header = []
    for c in columns:
        title = COLUMN_TITLES[c]
        if c == state.sort:
            title += " ▼" if state.descending else " ▲"
        header.append(pad(title, widths[c], c in NUMERIC))
    head_text = " ".join(header)
    out: list[Line] = [[(head_text, "header")]]
    if state.filter and not state.editing_filter:
        shown = f"  filter: {state.filter}"
        out[0] = [(fit(head_text, max(0, width - len(shown))), "header"), (shown, "bold")]

    rows = state.shown_processes()
    if not rows:
        what = (f"No process names contain “{state.filter}”." if state.filter
                else "Reading the processes…")
        return out + [[(what, "dim")]]
    state.scroll["processes"] = min(state.scroll["processes"], state.max_scroll("processes"))
    start = state.scroll["processes"]
    for row in rows[start:start + max(0, height - 1)]:
        cells = [pad(cell_text(row, c), widths[c], c in NUMERIC) for c in columns]
        out.append([(" ".join(cells), "normal")])
    return out


def cell_text(row, column: str) -> str:
    if column == "name":
        return row.name
    if column == "pid":
        return str(row.pid)
    if column == "user":
        return row.user
    if column == "cpu":
        return format_percent(row.cpu)
    if column == "memory":
        return format_bytes(row.memory)
    if column == "gpu":
        return format_percent(row.gpu) if row.gpu is not None else ""
    raise KeyError(column)


# -- Logs -----------------------------------------------------------------------------

def logs(state: WatchState, width: int, height: int) -> list[Line]:
    status = ("Following new lines" if state.following else "Paused: f follows again")
    journal = " · no systemd lines (no journalctl)" if state.journal is False else ""
    out: list[Line] = [[(f"{status} · {len(state.logs)} of the last "
                         f"{state.logs.maxlen} lines kept{journal}", "header")]]
    if not state.logs:
        return out + [[("Nothing logged since this view started; "
                        "new lines show here.", "dim")]]
    start = state.log_offset()
    lines = list(islice(state.logs, start, start + max(0, height - 1)))
    tag_width = max(len(p) for p, _ in lines) if lines else 0
    for program, text in lines:
        out.append([(program.ljust(tag_width) + "  ", "dim"), (text, level_style(text))])
    return out


def level_style(text: str) -> str:
    """Errors in bold; each line also names its level."""
    return "bold" if " ERROR " in text or " CRITICAL " in text else "normal"

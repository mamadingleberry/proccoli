"""What ``proccoli --watch`` shows, without a terminal.

The devices and their latest readings, the process rows with their sort
column and name filter, the log lines (a bounded ``deque``), the tab
shown and each tab's scroll position. Key presses become calls on it
(``handle_key``); ``render`` turns it into screen lines.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterable, Optional

TABS = ("overview", "processes", "logs")
TAB_TITLES = {"overview": "Overview", "processes": "Processes", "logs": "Logs"}

DEFAULT_LOG_LINES = 1000
MIN_LOG_LINES = 10
MAX_LOG_LINES = 100_000

# The Processes columns, in order. Narrow terminals drop them from the
# right, so the ones that matter most come first.
COLUMNS = ("name", "cpu", "memory", "gpu", "pid", "user")
COLUMN_TITLES = {"name": "Name", "cpu": "CPU", "memory": "Memory", "gpu": "GPU",
                 "pid": "PID", "user": "User"}
# Numbers sort largest first; words from A.
DESCENDING_FIRST = {"cpu", "memory", "gpu"}


@dataclass(frozen=True)
class ProcessRow:
    name: str
    pid: int
    user: str
    cpu: float            # percent
    memory: int           # bytes, resident
    gpu: Optional[float]  # percent; None: no GPU reports it

    @classmethod
    def from_info(cls, info, gpu_use: dict) -> "ProcessRow":
        return cls(info.name, info.pid, info.user, info.cpu, info.memory,
                   gpu_use.get(info.pid) if gpu_use else None)


class WatchState:
    def __init__(self, log_lines: int = DEFAULT_LOG_LINES) -> None:
        self.tab = TABS[0]
        self.running: Optional[bool] = None     # None: not known yet
        self.devices: list[dict] = []           # as the recorder describes them
        self.readings: dict[str, object] = {}   # device id -> latest snapshot
        self.processes: list[ProcessRow] = []
        self.sort = "cpu"
        self.descending = True
        self.filter = ""
        self.editing_filter = False
        self.logs: deque[tuple[str, str]] = deque(maxlen=log_lines)   # (program, line)
        # systemd's lines about the recorder: None until known; False
        # where there's no journalctl.
        self.journal: Optional[bool] = None
        self.following = True
        self.scroll = {tab: 0 for tab in TABS}
        self.view_height = 1                    # body rows, set by each draw
        self.overview_rows = 0                  # the Overview's lines, set by each draw

    # -- what's coming in ---------------------------------------------------------------

    def set_devices(self, devices: Iterable[dict]) -> None:
        self.running = True
        self.devices = list(devices)
        known = {d["id"] for d in self.devices}
        self.readings = {i: s for i, s in self.readings.items() if i in known}

    def add_device(self, device: dict) -> None:
        self.devices = [d for d in self.devices if d["id"] != device["id"]] + [device]

    def remove_device(self, device_id: str) -> None:
        self.devices = [d for d in self.devices if d["id"] != device_id]
        self.readings.pop(device_id, None)

    def set_readings(self, readings: dict) -> None:
        self.readings.update(readings)

    def recorder_gone(self) -> None:
        self.running = False
        self.devices = []
        self.readings = {}

    def set_processes(self, rows: Iterable[ProcessRow]) -> None:
        self.processes = list(rows)
        self._clamp("processes")

    def add_log_lines(self, lines: Iterable[tuple[str, str]]) -> None:
        lines = list(lines)
        dropped = max(0, len(self.logs) + len(lines) - (self.logs.maxlen or 0))
        self.logs.extend(lines)
        if not self.following:
            # Keep the lines on screen still: older ones fall off the
            # front of the deque, so the offset moves back with them.
            self.scroll["logs"] = max(0, self.scroll["logs"] - dropped)

    # -- what's shown -------------------------------------------------------------------

    def shown_processes(self) -> list[ProcessRow]:
        needle = self.filter.casefold()
        rows = [r for r in self.processes if needle in r.name.casefold()]

        def key(r: ProcessRow):
            value = getattr(r, self.sort)
            if value is None:
                value = -1.0
            return (value.casefold() if isinstance(value, str) else value, r.pid)
        return sorted(rows, key=key, reverse=self.descending)

    def row_count(self, tab: Optional[str] = None) -> int:
        tab = tab or self.tab
        if tab == "processes":
            return len(self.shown_processes())
        if tab == "logs":
            return len(self.logs)
        return self.overview_rows

    def max_scroll(self, tab: Optional[str] = None) -> int:
        return max(0, self.row_count(tab) - self.view_height)

    def log_offset(self) -> int:
        """The first log line on screen: the last page while following."""
        return self.max_scroll("logs") if self.following else min(
            self.scroll["logs"], self.max_scroll("logs"))

    # -- keys ---------------------------------------------------------------------------

    def handle_key(self, key: str) -> bool:
        """Act on a key (``terminal.key_name``'s names, or a character).
        False: quit."""
        if self.editing_filter:
            self._filter_key(key)
            return True
        if key in ("q", "Q", "ctrl-c"):
            return False
        if key == "tab":
            self.show_tab(TABS[(TABS.index(self.tab) + 1) % len(TABS)])
        elif key == "btab":
            self.show_tab(TABS[(TABS.index(self.tab) - 1) % len(TABS)])
        elif key in ("1", "2", "3"):
            self.show_tab(TABS[int(key) - 1])
        elif key in ("up", "down", "pgup", "pgdn", "home", "end"):
            self._scroll_key(key)
        elif self.tab == "processes" and key == "s":
            self.sort = COLUMNS[(COLUMNS.index(self.sort) + 1) % len(COLUMNS)]
            self.descending = self.sort in DESCENDING_FIRST
        elif self.tab == "processes" and key == "S":
            self.descending = not self.descending
        elif self.tab == "processes" and key == "/":
            self.editing_filter = True
        elif self.tab == "processes" and key == "esc":
            self.filter = ""
        elif self.tab == "logs" and key == "f":
            self._set_following(not self.following)
        return True

    def show_tab(self, tab: str) -> None:
        self.tab = tab
        self.editing_filter = False

    def _filter_key(self, key: str) -> None:
        if key == "enter":
            self.editing_filter = False
        elif key == "esc":
            self.filter, self.editing_filter = "", False
        elif key == "backspace":
            self.filter = self.filter[:-1]
        elif len(key) == 1 and key.isprintable():
            self.filter += key
        self.scroll["processes"] = 0

    def _scroll_key(self, key: str) -> None:
        tab = self.tab
        page = max(1, self.view_height - 1)
        now = self.log_offset() if tab == "logs" else self.scroll[tab]
        target = {"up": now - 1, "down": now + 1, "pgup": now - page, "pgdn": now + page,
                  "home": 0, "end": self.max_scroll()}[key]
        self.scroll[tab] = max(0, min(target, self.max_scroll()))
        if tab == "logs":
            # Moving back stops following; reaching the end follows again.
            if key in ("up", "pgup", "home"):
                self.following = False
            elif self.scroll["logs"] >= self.max_scroll("logs"):
                self.following = True

    def _set_following(self, on: bool) -> None:
        if not on:
            self.scroll["logs"] = self.log_offset()
        self.following = on

    def _clamp(self, tab: str) -> None:
        self.scroll[tab] = min(self.scroll[tab], self.max_scroll(tab))

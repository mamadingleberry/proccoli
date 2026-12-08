"""systemd's own lines about the recorder's service, for ``--watch``'s
Logs tab: started, stopped, failed, the memory it peaked at. The log files
can't hold these, and they're what explains a recorder that went missing.

Only systemd's lines: the recorder's own output reaches the journal too,
but it's already in its log file. The last few are shown at start (the
stop that made you look), then new ones as they come. Where there's no
``journalctl`` (no systemd), there are none, and the tab says so.
"""

from __future__ import annotations

import time
from typing import Callable, Optional

from ..core.background import UNIT

PROGRAM = "systemd"
RECENT = 10
ARGV = ["journalctl", "--user", f"--unit={UNIT}", f"SYSLOG_IDENTIFIER={PROGRAM}",
        "--follow", "--output=json", f"--lines={RECENT}"]

# syslog priorities as the log files' levels.
LEVELS = {0: "CRITICAL", 1: "CRITICAL", 2: "CRITICAL", 3: "ERROR", 4: "WARNING"}


def journal_line(record) -> Optional[str]:
    """A journal entry (``journalctl -o json``) as the log files write a
    line: ``2026-11-28T13:26:42.735Z INFO Stopped proccoli.service…``.
    None for an entry without a message."""
    if not isinstance(record, dict):
        return None
    message = record.get("MESSAGE")
    if isinstance(message, list):           # not valid UTF-8: sent as bytes
        message = bytes(b for b in message if isinstance(b, int) and 0 <= b < 256).decode(
            "utf-8", "replace")
    if not isinstance(message, str) or not message:
        return None
    try:
        seconds = int(record.get("__REALTIME_TIMESTAMP")) / 1_000_000
    except (TypeError, ValueError):
        seconds = time.time()
    try:
        level = LEVELS.get(int(record.get("PRIORITY")), "INFO")
    except (TypeError, ValueError):
        level = "INFO"
    from mamadingleberry_app.core.units import iso_utc
    return f"{iso_utc(seconds)} {level} {message.rstrip()}"


class JournalFollower:
    """``start(on_lines)`` follows the journal through ``system``'s stream
    reader; ``on_lines([(program, line)])`` gets each new entry.
    ``available`` is False where there's no ``journalctl``."""

    def __init__(self, system) -> None:
        self.system = system
        self.available = system.which("journalctl") is not None
        self._reader = None
        self._handlers: list[int] = []

    def start(self, on_lines: Callable[[list], None]) -> None:
        if not self.available or self._reader is not None:
            return

        def record(_reader, entry) -> None:
            line = journal_line(entry)
            if line is not None:
                on_lines([(PROGRAM, line)])

        self._reader = self.system.stream_reader()
        self._handlers = [self._reader.connect("record", record)]
        self._reader.start(ARGV)

    def stop(self) -> None:
        if self._reader is None:
            return
        for handler in self._handlers:
            self._reader.disconnect(handler)
        self._handlers = []
        self._reader.stop()
        self._reader = None

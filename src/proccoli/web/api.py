"""The web view's answers: JSON for the page, and its live stream as
Server-Sent Events. Display-free, and free of any server, so each is
tested on its own.

The recorder's readings are passed on as the JSON text it sent: the
server never parses them, and the page reads only what it shows.
"""

from __future__ import annotations

import json
from typing import Iterable, Mapping, Optional

# The chart's time ranges (seconds), as the page offers them.
RANGES = {"5m": 5 * 60, "1h": 3600, "24h": 24 * 3600, "7d": 7 * 24 * 3600}
DEFAULT_RANGE = "1h"
POINTS = 120                  # points across the chart, whatever the range
TOP_PROCESSES = 10


def dumps(data) -> bytes:
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()


def event(name: str, data_text: str) -> bytes:
    """One Server-Sent Event. A line break in the data would end it
    early, so each line goes in its own ``data:`` field (the browser
    joins them back)."""
    lines = "".join(f"data: {line}\n" for line in data_text.split("\n"))
    return f"event: {name}\n{lines}\n".encode()


def readings_event(time_ms: int, payload_text: str) -> bytes:
    """The recorder's ``Readings`` as an event: its JSON as it came."""
    return event("readings", f'{{"time":{int(time_ms)},"devices":{payload_text}}}')


def devices_json(devices: Iterable[Mapping], running: bool) -> bytes:
    """What the recorder reads, as it described it (each device's id,
    name, kind...), and whether it's running."""
    return dumps({"running": running, "devices": list(devices)})


def range_seconds(name: Optional[str]) -> int:
    return RANGES.get(name or "", RANGES[DEFAULT_RANGE])


def history_json(db, now_ms: int, range_s: int, points: int = POINTS) -> bytes:
    """Each recorded device's usage (percent) over the last ``range_s``
    seconds, in ``points`` averages: ``{"start", "step", "devices":
    {id: {"name", "kind", "values": [percent or null]}}}``, ``null``
    where nothing was recorded. ``db``: a read-only ``HistoryDb``, or
    None when there's no history yet."""
    step = max(1, range_s * 1000 // points)
    start = now_ms - points * step
    out: dict = {"start": start, "step": step, "devices": {}}
    if db is None:
        return dumps(out)
    from ..core.history_store import bucket_values
    for device in db.devices():
        tbl = device["table"]
        usage = [r["col"] for r in db.readings(tbl) if r["name"] == "usage"]
        if not usage:
            continue
        slots = bucket_values(db, tbl, {"usage": usage[0]}, start, points, step)
        values = []
        for i in range(points):
            value = slots.get(i, {}).get("usage")
            values.append(None if value is None else round(value, 1))
        out["devices"][device["id"]] = {"name": device["name"], "kind": device["kind"],
                                        "values": values}
    return dumps(out)


def processes_json(processes: Iterable, gpu_use: Mapping[int, float],
                   count: int = TOP_PROCESSES) -> bytes:
    """The busiest processes by processor use: each one's name, PID,
    user, processor percent, memory (bytes) and GPU percent (null where
    no GPU reports it)."""
    rows = sorted(processes, key=lambda p: (-p.cpu, -p.memory, p.pid))[:count]
    return dumps({"processes": [
        {"name": p.name, "pid": p.pid, "user": p.user, "cpu": round(p.cpu, 1),
         "memory": p.memory, "gpu": gpu_use.get(p.pid)} for p in rows]})

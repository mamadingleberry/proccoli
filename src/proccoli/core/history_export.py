"""*Export Statistics…*: readings from the history database, for a range
the user picks (``ExportScope``: this session, the last hour, day or
week, or everything saved), as files in a folder the user picks.

``export_range`` writes into a new folder inside the chosen one
(``proccoli-statistics-20261124T101530Z``, never over existing files):

- one CSV file per device and level (RFC 4180, UTF-8, ``\\r\\n`` line
  ends): ``time_utc`` (ISO 8601 UTC with milliseconds), then
  ``<reading>_<unit>`` columns in their real units (``usage_percent``,
  ``read_bytes_per_second``), empty for no reading. Each moment comes
  from the most detailed level that still holds it, so no time appears
  twice: ``<device>.csv`` (every reading), older than that
  ``<device>-minutes.csv``, older still ``<device>-hours.csv`` (both with
  ``_avg``/``_min``/``_max`` columns);
- ``export.json``: Proccoli's version, the scope and its range (UTC), the
  runs in it (``sessions``: gaps between them are times Proccoli wasn't
  recording),
  the machine (``machine``: OS, kernel, architecture, computer model; never
  the host name), each device's details (``devices``: name, kind,
  description and properties as they were during the export, with any
  ``changes``) and each file's device, kind, level and columns with
  units;
- ``devices.csv``: the same device details for spreadsheets, one row per
  device and property (long form: every kind has different properties).

Properties that identify the machine (``IDENTIFYING``: a network card's
hardware address) are left out unless ``include_addresses``. Devices
recorded before the history kept their details get what they are now
(``current``), marked ``"as_of": "export"``.

With ``include_database``, a consistent copy of the database itself
(``history.sqlite3``) goes in too.

It opens its own read-only connection, so it can run on a worker thread
while the main loop keeps recording. ``progress(done, total)`` is called
after each device; setting ``cancel`` stops it between hour-long chunks
and removes the folder (``ExportCancelled``). ``estimate`` says how big an
export will be before it starts.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import shutil
import threading
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Callable, Mapping, Optional, Sequence

from .. import APP_NAME
from .history_db import DAY_MS, HOUR_MS, HistoryDb, from_fixed
from mamadingleberry_app.core.units import iso_utc

CHUNK_MS = 3_600_000            # rows read an hour at a time
# Properties left out of exports unless asked: they identify the machine.
IDENTIFYING = frozenset({"Hardware Address"})
DEVICES_CSV = "devices.csv"
DATABASE_COPY = "history.sqlite3"
# Levels, coarsest first: (table suffix, file suffix, manifest name).
LEVEL_FILES = (("_h", "-hours", "hours"), ("_m", "-minutes", "minutes"), ("", "", "detail"))
SUMMARY_PARTS = ("avg", "min", "max")
# Rough CSV widths for the estimate: a time stamp and line end, a value.
ROW_BYTES, VALUE_BYTES = 26, 6


class ExportScope(str, Enum):
    SESSION = "session"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    ALL = "all"

    @property
    def label(self) -> str:
        return SCOPE_LABELS[self]


SCOPE_LABELS = {ExportScope.SESSION: "This Session", ExportScope.HOUR: "Last Hour",
                ExportScope.DAY: "Last Day", ExportScope.WEEK: "Last Week",
                ExportScope.ALL: "All Saved History"}
SCOPE_SPANS = {ExportScope.HOUR: HOUR_MS, ExportScope.DAY: DAY_MS,
               ExportScope.WEEK: 7 * DAY_MS}


def scope_range(scope: ExportScope, now_ms: int, session_start: Optional[int],
                oldest: Optional[int]) -> Optional[tuple[int, int]]:
    """``(start, end)`` in UTC ms of what ``scope`` covers, ending now; None
    when there's nothing to export."""
    scope = ExportScope(scope)
    if scope is ExportScope.SESSION:
        start = session_start
    elif scope is ExportScope.ALL:
        start = oldest
    else:
        start = now_ms - SCOPE_SPANS[scope]
    return None if start is None else (start, now_ms)


class ExportCancelled(Exception):
    """The export was cancelled; its folder is gone."""


@dataclass
class Estimate:
    rows: int                  # CSV rows, every device and level
    bytes: int                 # about how much it writes
    sessions: int              # runs in the range


def estimate(db_path: Path, start_ms: int, end_ms: int,
             include_database: bool = False) -> Estimate:
    """How big an export of ``[start_ms, end_ms)`` will be, from row counts
    split as ``export_range`` splits them."""
    db = HistoryDb(db_path, readonly=True)
    try:
        rows = size = 0
        for device in db.devices():
            tbl = device["table"]
            values = len(db.readings(tbl))
            for (suffix, _, _), (lo, hi) in zip(LEVEL_FILES, level_ranges(db, tbl, start_ms,
                                                                          end_ms)):
                if lo >= hi:
                    continue
                n = db.count_between(tbl, lo, hi, suffix)
                width = values * (len(SUMMARY_PARTS) if suffix else 1)
                rows += n
                size += n * (ROW_BYTES + VALUE_BYTES * width)
        if include_database:
            size += os.path.getsize(db_path)
        return Estimate(rows, size, len(sessions_in(db, start_ms, end_ms)))
    finally:
        db.close()


def level_ranges(db: HistoryDb, tbl: str, start_ms: int,
                 end_ms: int) -> list[tuple[int, int]]:
    """``[start, end)`` per level (hours, minutes, detail) of one device:
    each level from where it begins up to where the finer one does."""
    detail_from = db.oldest(tbl)
    detail_from = end_ms if detail_from is None else detail_from
    minutes_from = db.oldest(tbl, "_m")
    minutes_from = detail_from if minutes_from is None else min(minutes_from, detail_from)
    clamp = lambda t: max(start_ms, min(t, end_ms))  # noqa: E731
    return [(start_ms, clamp(minutes_from)),
            (clamp(minutes_from), clamp(detail_from)),
            (clamp(detail_from), end_ms)]


def sessions_in(db: HistoryDb, start_ms: int, end_ms: int) -> list[tuple[int, int]]:
    """The runs that overlap ``[start_ms, end_ms)``."""
    return [(s, e) for s, e in db.sessions() if s < end_ms and e >= start_ms]


def format_value(value: Optional[float]) -> str:
    """Plain decimal (no exponent), at most 3 decimals; empty for none."""
    if value is None:
        return ""
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.3f}".rstrip("0").rstrip(".")


def file_stem(device_id: str) -> str:
    """A safe file name for a device ID (``gpu-0000:02:00.0`` ->
    ``gpu-0000-02-00.0``)."""
    return re.sub(r"[^A-Za-z0-9._-]+", "-", device_id).strip(".") or "device"


EXPORT_FILE_MODE = 0o600          # what's exported is as private as the history


def folder_name(now_s: float) -> str:
    stamp = iso_utc(now_s)[:19].replace("-", "").replace(":", "")
    return f"{APP_NAME.lower()}-statistics-{stamp}Z"


def new_folder(parent: Path, now_s: float) -> Path:
    """A folder that doesn't exist yet (``… (2)`` if it does), readable
    only by you, like the history it comes from."""
    base = parent / folder_name(now_s)
    path, n = base, 1
    while path.exists():
        n += 1
        path = base.with_name(f"{base.name} ({n})")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.mkdir(mode=0o700)
    path.chmod(0o700)                   # whatever the umask
    return path


@dataclass
class ExportResult:
    folder: Path
    files: list[str] = field(default_factory=list)
    rows: int = 0


def _csv_line(fields) -> str:
    out = io.StringIO()
    csv.writer(out, lineterminator="\r\n").writerow(fields)
    return out.getvalue()


def export_session(db_path: Path, parent: Path, start_ms: int, end_ms: int,
                   version: str = "", **kwargs) -> ExportResult:
    """This session: ``export_range`` with its scope."""
    return export_range(db_path, parent, start_ms, end_ms, version=version,
                        scope=ExportScope.SESSION, **kwargs)


def export_range(db_path: Path, parent: Path, start_ms: int, end_ms: int,
                 version: str = "", scope: ExportScope = ExportScope.SESSION,
                 now_s: Optional[float] = None,
                 progress: Optional[Callable[[int, int], None]] = None,
                 machine: Optional[Mapping[str, str]] = None,
                 current: Optional[Mapping[str, Mapping]] = None,
                 include_addresses: bool = False, include_database: bool = False,
                 cancel: Optional[threading.Event] = None) -> ExportResult:
    """Write the readings from ``start_ms`` to ``end_ms`` (UTC ms) into a
    new folder in ``parent``. ``machine`` is ``machine_info``;
    ``current`` maps device IDs to ``{"description", "properties"}`` as
    they are now (for devices the history has no details of)."""
    import time
    scope = ExportScope(scope)
    db = HistoryDb(db_path, readonly=True)
    result = None
    try:
        result = ExportResult(new_folder(Path(parent), time.time() if now_s is None else now_s))
        span = {"start_utc": iso_utc(start_ms / 1000), "end_utc": iso_utc(end_ms / 1000)}
        manifest = {"application": APP_NAME, "version": version, "scope": scope.value,
                    "range": span}
        if scope is ExportScope.SESSION:
            manifest["session"] = span
        manifest["sessions"] = [{"start_utc": iso_utc(s / 1000), "end_utc": iso_utc(e / 1000)}
                                for s, e in sessions_in(db, start_ms, end_ms)]
        manifest.update({"machine": {"proccoli_version": version, **dict(machine or {})},
                         "devices": [], "files": []})
        devices = db.devices()
        for done, device in enumerate(devices, 1):
            _check(cancel)
            before = len(manifest["files"])
            _export_device(db, device, result, manifest, start_ms, end_ms, cancel)
            files = [f["file"] for f in manifest["files"][before:]]
            if files:
                manifest["devices"].append(device_details(
                    db, device, start_ms, end_ms, (current or {}).get(device["id"]),
                    include_addresses, files))
            if progress is not None:
                progress(done, len(devices))
        _write(result.folder / DEVICES_CSV, devices_csv(manifest["devices"]))
        result.files.append(DEVICES_CSV)
        if include_database:
            _check(cancel)
            copy = result.folder / DATABASE_COPY
            # Created private first: SQLite would make it with the umask's
            # mode, and its journal takes the database file's.
            os.close(os.open(copy, os.O_WRONLY | os.O_CREAT | os.O_EXCL, EXPORT_FILE_MODE))
            db.backup_to(copy)
            result.files.append(DATABASE_COPY)
            manifest["database"] = DATABASE_COPY
        _write(result.folder / "export.json", json.dumps(manifest, indent=2,
                                                         ensure_ascii=False) + "\n")
        result.files.append("export.json")
        return result
    except ExportCancelled:
        if result is not None:
            shutil.rmtree(result.folder, ignore_errors=True)
        raise
    finally:
        db.close()


def _check(cancel: Optional[threading.Event]) -> None:
    if cancel is not None and cancel.is_set():
        raise ExportCancelled()


def _visible(properties: Mapping[str, str], include_addresses: bool) -> dict[str, str]:
    return {k: v for k, v in properties.items() if include_addresses or k not in IDENTIFYING}


def device_details(db: HistoryDb, device: dict, start_ms: int, end_ms: int,
                   current: Optional[Mapping], include_addresses: bool = False,
                   files: Sequence[str] = ()) -> dict:
    """What ``device`` was during the export: the details in effect at its
    end, with each change before that (time and what changed)."""
    rows = db.device_info(device["table"], start_ms, end_ms)
    out = {"device": device["id"], "name": device["name"], "kind": device["kind"],
           "files": list(files)}
    if not rows:
        now = current or {}
        out.update(description=now.get("description", ""),
                   properties=_visible(now.get("properties", {}), include_addresses),
                   as_of="export")
        return out
    shown = [(r["time"], r["description"], _visible(r["properties"], include_addresses))
             for r in rows]
    changes, previous = [], None
    for time_ms, description, props in shown:
        if previous is not None:
            change = {"time_utc": iso_utc(max(time_ms, start_ms) / 1000)}
            if description != previous[0]:
                change["description"] = description
            changed = {k: v for k, v in props.items() if previous[1].get(k) != v}
            removed = [k for k in previous[1] if k not in props]
            if changed:
                change["properties"] = changed
            if removed:
                change["removed"] = removed
            if len(change) > 1:
                changes.append(change)
        previous = (description, props)
    out.update(description=previous[0], properties=previous[1], as_of="history",
               since_utc=iso_utc(max(shown[0][0], start_ms) / 1000))
    if changes:
        out["changes"] = changes
    return out


def devices_csv(devices: Sequence[Mapping]) -> str:
    """One row per device and property (a device without any gets one
    row), as the details stood at the end of the export."""
    lines = [_csv_line(["device_id", "name", "kind", "description", "property", "value",
                        "files"])]
    for d in devices:
        base = [d["device"], d["name"], d["kind"], d.get("description", "")]
        files = " ".join(d.get("files", ()))
        for key, value in (d.get("properties") or {"": ""}).items():
            lines.append(_csv_line(base + [key, value, files]))
    return "".join(lines)


def _export_device(db: HistoryDb, device: dict, result: ExportResult, manifest: dict,
                   start_ms: int, end_ms: int,
                   cancel: Optional[threading.Event] = None) -> None:
    tbl, stem = device["table"], file_stem(device["id"])
    readings = db.readings(tbl)
    if not readings:
        return
    ranges = level_ranges(db, tbl, start_ms, end_ms)
    for (suffix, file_suffix, level), (lo, hi) in zip(LEVEL_FILES, ranges):
        if lo >= hi:
            continue
        parts = SUMMARY_PARTS if suffix else ()
        cols = [f"{r['col']}_{p}" for r in readings for p in parts] if parts else \
            [r["col"] for r in readings]
        scales = [r["scale"] for r in readings for _ in (parts or (None,))]
        name = f"{stem}{file_suffix}.csv"
        n = _write_level(db, tbl, suffix, result.folder / name, cols, scales, lo, hi, cancel)
        if n:
            result.rows += n
            result.files.append(name)
            manifest["files"].append(_describe(name, device, level, readings, parts))


def _describe(name: str, device: dict, level: str, readings, parts=()) -> dict:
    columns = [{"column": "time_utc", "unit": "ISO 8601 UTC"}]
    for r in readings:
        for col in ([f"{r['col']}_{p}" for p in parts] or [r["col"]]):
            columns.append({"column": col, "reading": r["name"], "unit": r["unit"]})
    return {"file": name, "device": device["id"], "name": device["name"],
            "kind": device["kind"], "level": level, "columns": columns}


def _write_level(db: HistoryDb, tbl: str, level: str, path: Path, cols, scales,
                 start_ms: int, end_ms: int,
                 cancel: Optional[threading.Event] = None) -> int:
    count = 0
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, EXPORT_FILE_MODE)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(_csv_line(["time_utc"] + cols))
        t = start_ms
        while t < end_ms:
            _check(cancel)
            chunk_end = min(t + CHUNK_MS, end_ms)
            for row in db.rows(tbl, cols, t, chunk_end, level):
                f.write(_csv_line([iso_utc(row[0] / 1000)] + [
                    format_value(from_fixed(v, s)) for v, s in zip(row[1:], scales)]))
                count += 1
            t = chunk_end
    if not count:
        path.unlink()
    return count


def _write(path: Path, text: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, EXPORT_FILE_MODE)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)

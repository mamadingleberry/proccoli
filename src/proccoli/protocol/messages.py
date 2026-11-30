"""Building the documented messages, on the recorder's side.

Every message is a JSON object with ``protocol`` (``[major, minor]``) and
``type``; the rest depends on the type (``docs/design/PROTOCOL.md``).
A device's readings are its snapshot's ``stats_values()`` and
``stats_units()``: the names the history and the exports already use, so
the three never disagree. Snapshots are read by their fields only, so
this module never needs a device class.
"""

from __future__ import annotations

import json
import math
from typing import Any, Mapping, Optional

from . import VERSION

DEVICE_FIELDS = ("id", "kind", "name", "description", "sort_name")


def message(kind: str, **fields: Any) -> dict:
    return {"protocol": list(VERSION), "type": kind, **fields}


def dumps(data: Mapping) -> str:
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def number(value: Any) -> Optional[float]:
    """A reading as JSON can carry it: None for no value, NaN or infinity."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def device(described: Mapping) -> dict:
    """A device in the documented form, from what its monitor says about
    itself (``Monitor.describe``): what to call it and how to sort it."""
    out = {k: str(described.get(k) or "") for k in DEVICE_FIELDS}
    out["id"] = str(described["id"])
    failed = described.get("failed")
    if isinstance(failed, Mapping):
        out["failed"] = {"message": str(failed.get("message") or "")}
    return out


def reading(snapshot, processes: Optional[Mapping[int, float]] = None) -> dict:
    """One device's latest reading: its percentage and short texts, every
    value it records with its unit, and, for a graphics card, each
    process's share of it in percent."""
    values = {str(k): number(v) for k, v in snapshot.stats_values().items()}
    units = snapshot.stats_units()
    out = {"usage": number(snapshot.usage),
           "usage_text": str(snapshot.usage_text or ""),
           "detail_text": str(snapshot.detail_text or ""),
           "values": values,
           "units": {k: str(units[k]) for k in values if k in units}}
    if processes is not None:
        out["processes"] = {str(pid): v for pid, v in
                            ((pid, number(u)) for pid, u in processes.items()) if v is not None}
    return out


def devices(described: list) -> dict:
    return message("devices", devices=[device(d) for d in described])


def readings(time_ms: int, by_id: Mapping[str, dict]) -> dict:
    return message("readings", time=int(time_ms), devices=dict(by_id))


def device_added(described: Mapping) -> dict:
    return message("device-added", device=device(described))


def device_removed(device_id: str) -> dict:
    return message("device-removed", id=str(device_id))


def status(fields: Mapping) -> dict:
    """``Status()``'s answer: the recorder's version and state."""
    return message("status", **fields)

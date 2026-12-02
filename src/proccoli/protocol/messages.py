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
# Proccoli's own window reads more than the protocol promises: what a
# device's page needs (its properties, icon, chart lines, a GPU's
# identity) and a graphics card's Details samples. They travel in these
# fields, unversioned; other readers ignore them, as they ignore any
# field they don't know.
INTERNAL = "x-proccoli"
INTERNAL_GPU = "x-proccoli-gpu"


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


def state_value(value: Any) -> Any:
    """A ``state`` figure as JSON can carry it: a number, a string or a
    boolean, or (since 1.2) a list of records whose values are those;
    None otherwise."""
    if isinstance(value, (list, tuple)):
        return [{str(k): _flat(v) for k, v in item.items()}
                for item in value if isinstance(item, Mapping)]
    return _flat(value)


def _flat(value: Any) -> Any:
    if isinstance(value, (bool, str)):
        return value
    return number(value)


def device(described: Mapping, internal: bool = True) -> dict:
    """A device in the documented form, from what its monitor says about
    itself (``Monitor.describe``): what to call it and how to sort it,
    and the rest of what it said for Proccoli's window (``INTERNAL``)."""
    out = {k: str(described.get(k) or "") for k in DEVICE_FIELDS}
    out["id"] = str(described["id"])
    failed = described.get("failed")
    if isinstance(failed, Mapping):
        out["failed"] = {"message": str(failed.get("message") or "")}
    rest = {k: v for k, v in described.items() if k not in DEVICE_FIELDS}
    if internal and rest:
        out[INTERNAL] = rest
    return out


def reading(snapshot, processes: Optional[Mapping[int, float]] = None) -> dict:
    """One device's latest reading: its percentage and short texts, every
    value it records, the figures its page shows that aren't recorded
    (``state``), each with its unit, and, for a graphics card, each
    process's share of it in percent."""
    values = {str(k): number(v) for k, v in snapshot.stats_values().items()}
    state = {str(k): state_value(v) for k, v in snapshot.state_values().items()}
    units = {**snapshot.stats_units(), **snapshot.state_units()}
    out = {"usage": number(snapshot.usage),
           "usage_text": str(snapshot.usage_text or ""),
           "detail_text": str(snapshot.detail_text or ""),
           "values": values,
           "state": state,
           "units": {k: str(units[k]) for k in (*values, *state) if k in units}}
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

"""Reading the documented messages, on a reader's side (``--watch``, the
browser view).

A reader takes a message whose major version is its own and ignores
fields and readings it doesn't know (``accepts``). A recorder older than
the protocol sends only its old form: ``from_old_readings`` and
``from_old_devices`` turn that into the same messages, so readers have
one form to read.
"""

from __future__ import annotations

from typing import Any, Mapping, NamedTuple, Optional

from . import VERSION
from . import messages


def accepts(message: Any) -> bool:
    """Whether a reader of this version can read ``message``."""
    if not isinstance(message, dict):
        return False
    version = message.get("protocol")
    return (isinstance(version, list) and len(version) >= 1 and version[0] == VERSION[0]
            and isinstance(message.get("type"), str))


def _percent(value: Any) -> Optional[float]:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) \
        else None


class Reading(NamedTuple):
    """A device's latest reading: what ``--watch`` shows of it."""
    usage: Optional[float] = None     # percent; None: the device has none
    usage_text: str = ""
    detail_text: str = ""

    @classmethod
    def from_message(cls, data: Any) -> "Reading":
        data = data if isinstance(data, dict) else {}
        return cls(_percent(data.get("usage")), str(data.get("usage_text") or ""),
                   str(data.get("detail_text") or ""))


def readings(message: Mapping) -> dict[str, Reading]:
    """``{device id: Reading}`` from a ``readings`` message."""
    found = message.get("devices")
    if not isinstance(found, dict):
        return {}
    return {str(i): Reading.from_message(d) for i, d in found.items()}


def gpu_use(message: Mapping) -> dict[int, float]:
    """``{pid: percent}`` from a ``readings`` message: each graphics
    card's per-process use, added up and capped at 100 %, as the window
    does."""
    out: dict[int, float] = {}
    found = message.get("devices")
    for data in (found.values() if isinstance(found, dict) else ()):
        processes = data.get("processes") if isinstance(data, dict) else None
        for pid, usage in (processes.items() if isinstance(processes, dict) else ()):
            value = _percent(usage)
            if str(pid).isdigit() and value is not None:
                out[int(pid)] = min(out.get(int(pid), 0.0) + value, 100.0)
    return out


# -- a recorder older than the protocol -------------------------------------------

def from_old_devices(described: list) -> dict:
    """A ``devices`` message from the old ``Devices()`` answer."""
    return messages.devices([d for d in described if isinstance(d, dict) and "id" in d])


def from_old_readings(time_ms: int, payload: Mapping) -> dict:
    """A ``readings`` message from the old ``Readings`` payload (each
    device's encoded snapshot, and a graphics card's process use). The
    old form names no units, so ``values`` stay empty."""
    out = {}
    for device_id, data in payload.items():
        data = data if isinstance(data, dict) else {}
        snap = data.get("snapshot") if isinstance(data.get("snapshot"), dict) else {}
        entry = {"usage": _percent(snap.get("usage")),
                 "usage_text": str(snap.get("usage_text") or ""),
                 "detail_text": str(snap.get("detail_text") or ""),
                 "values": {}, "units": {}}
        processes = (data.get("gpu") or {}).get("processes") \
            if isinstance(data.get("gpu"), dict) else None
        if isinstance(processes, dict):
            entry["processes"] = {str(pid): value for pid, value in (
                (pid, _percent(u.get("usage")) if isinstance(u, dict) else None)
                for pid, u in processes.items()) if value is not None}
        out[str(device_id)] = entry
    return messages.readings(time_ms, out)

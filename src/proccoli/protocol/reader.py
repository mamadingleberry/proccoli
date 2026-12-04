"""Reading the documented messages, on a reader's side (``--watch``, the
browser view).

A reader takes a message whose major version is its own and ignores
fields and readings it doesn't know (``accepts``).
"""

from __future__ import annotations

from typing import Any, Mapping, NamedTuple, Optional

from . import VERSION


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

"""The window's snapshots, rebuilt from the recorder's documented messages.

A ``readings`` message carries each device's reading as plain values
(``values``: what the history records; ``state``: what a page shows that
the history doesn't keep). ``snapshot`` turns one back into the snapshot
class a local monitor would have made, by the device's kind, so the
window's pages, sidebar and history read it unchanged and no class name
crosses the bus. A value a message lacks keeps the field's default.
Display-free.
"""

from __future__ import annotations

from typing import Any, Callable, Mapping, Optional

from ..core.history_store import DETAIL_PREFIX
from ..gpu.backend import GpuSummary
from ..gpu.controller import GpuSnapshot
from .base import Snapshot
from .battery import BatterySnapshot
from .bluetooth import OTHER_KIND, BluetoothDevice, BluetoothSnapshot
from .cpu import CpuSnapshot
from .demo import DemoSnapshot
from .drive import DriveSnapshot
from .memory import MemorySnapshot
from .network import NetworkSnapshot


def _number(value: Any) -> Optional[float]:
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _int(value: Any) -> int:
    number = _number(value)
    return int(number) if number is not None else 0


def _float(value: Any) -> float:
    number = _number(value)
    return float(number) if number is not None else 0.0


class _Reading:
    """One device's reading, read safely: missing or mistyped values are
    None."""

    def __init__(self, data: Mapping) -> None:
        self.values = data.get("values") if isinstance(data.get("values"), dict) else {}
        self.state = data.get("state") if isinstance(data.get("state"), dict) else {}
        self.units = data.get("units") if isinstance(data.get("units"), dict) else {}

    def value(self, name: str) -> Optional[float]:
        return _number(self.values.get(name))

    def figure(self, name: str) -> Optional[float]:
        return _number(self.state.get(name))

    def text(self, name: str) -> Optional[str]:
        value = self.state.get(name)
        return value if isinstance(value, str) else None

    def flag(self, name: str) -> bool:
        return self.state.get(name) is True

    def records(self, name: str) -> list[dict]:
        value = self.state.get(name)
        return [r for r in value if isinstance(r, dict)] if isinstance(value, list) else []


def _cpu(r: _Reading, base: dict) -> CpuSnapshot:
    threads = sorted((int(k[3:]), k) for k in r.values if k[:3] == "cpu" and k[3:].isdigit())
    return CpuSnapshot(**base, per_thread=[r.value(k) for _, k in threads],
                       temperature_c=r.value("temperature"),
                       frequency_hz=r.figure("frequency"), uptime_s=r.figure("uptime"))


def _memory(r: _Reading, base: dict) -> MemorySnapshot:
    return MemorySnapshot(**base, total=_int(r.value("total")), used=_int(r.value("used")),
                          available=_int(r.figure("available")),
                          swap_total=_int(r.value("swap-total")),
                          swap_used=_int(r.value("swap-used")))


def _drive(r: _Reading, base: dict) -> DriveSnapshot:
    return DriveSnapshot(**base, read_bps=_float(r.value("read")),
                         write_bps=_float(r.value("write")),
                         total_read=_int(r.figure("total-read")),
                         total_written=_int(r.figure("total-written")))


def _network(r: _Reading, base: dict) -> NetworkSnapshot:
    return NetworkSnapshot(**base, rx_bps=_float(r.value("rx")), tx_bps=_float(r.value("tx")),
                           total_rx=_int(r.figure("total-rx")),
                           total_tx=_int(r.figure("total-tx")),
                           link_speed_mbps=r.figure("link-speed"),
                           network_name=r.text("network-name"))


def _battery(r: _Reading, base: dict) -> BatterySnapshot:
    return BatterySnapshot(**base, charge=r.value("usage"), power_w=r.value("power"),
                           state=r.text("state") or "")


def _bluetooth(r: _Reading, base: dict) -> BluetoothSnapshot:
    devices = []
    for d in r.records("devices"):
        battery = _number(d.get("battery"))
        devices.append(BluetoothDevice(
            str(d.get("name") or ""), str(d.get("kind") or OTHER_KIND[0]),
            str(d.get("icon") or OTHER_KIND[1]),
            int(battery) if battery is not None else None, str(d.get("codec") or ""),
            str(d.get("key") or "")))
    return BluetoothSnapshot(**base, powered=r.flag("powered"),
                             discoverable=r.flag("discoverable"), devices=devices,
                             rx_bps=r.value("rx"), tx_bps=r.value("tx"))


def _demo(r: _Reading, base: dict) -> DemoSnapshot:
    return DemoSnapshot(**base, read=_float(r.value("read")), write=_float(r.value("write")))


def _gpu(r: _Reading, base: dict) -> GpuSnapshot:
    summary = GpuSummary(
        usage=r.value("usage"), encode=r.value("encode"), decode=r.value("decode"),
        combined_video=r.flag("combined-video"),
        vram_used=_optional_int(r.value("vram-used")),
        vram_total=_optional_int(r.value("vram-total")),
        gtt_used=_optional_int(r.value("gtt-used")),
        gtt_total=_optional_int(r.value("gtt-total")),
        shared_memory=r.flag("shared-memory"),
        frequency_hz=r.value("frequency"), vram_frequency_hz=r.value("vram-frequency"),
        power_w=r.value("power"), power_cap_w=r.figure("power-cap"),
        power_is_package=r.flag("power-is-package"), temperature_c=r.value("temperature"))
    detail = {k[len(DETAIL_PREFIX):]: r.value(k) for k in r.values if k.startswith(DETAIL_PREFIX)}
    units = {k: str(r.units.get(DETAIL_PREFIX + k, "")) for k in detail}
    return GpuSnapshot(**base, summary=summary, detail=detail, detail_units=units)


def _optional_int(value: Optional[float]) -> Optional[int]:
    return int(value) if value is not None else None


BUILDERS: dict[str, Callable[[_Reading, dict], Snapshot]] = {
    "cpu": _cpu, "memory": _memory, "drive": _drive, "network": _network,
    "battery": _battery, "bluetooth": _bluetooth, "demo": _demo, "gpu": _gpu}


def snapshot(kind: str, data: Any, now: float) -> Optional[Snapshot]:
    """The snapshot a device of ``kind`` would have made of the reading
    ``data``, at ``now`` on this process's clock; a plain ``Snapshot`` for
    a kind this window doesn't know, None for no reading."""
    if not isinstance(data, dict):
        return None
    usage = _number(data.get("usage"))
    base = {"time": now, "usage": usage,
            "usage_text": str(data.get("usage_text") or ""),
            "detail_text": str(data.get("detail_text") or "")}
    build = BUILDERS.get(kind)
    return build(_Reading(data), base) if build is not None else Snapshot(**base)

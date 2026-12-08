"""What a device's sidebar entry and Overview card show, from its monitor
alone: so an entry works before its page is built, which
Lightweight Mode relies on (pages built on first visit). Device pages
answer ``sidebar_summary()`` from here too, so both always agree.
"""

from __future__ import annotations

from typing import Optional

from mamadingleberry_app.core.units import Base, TemperatureUnit, device_facts, format_rate
from mamadingleberry_app.core.axes import network_top
from ..devices.base import DeviceKind
from .page import SidebarSummary


def sort_name_for(monitor) -> str:
    """Where a device sorts within its sidebar group (``Monitor.sort_name()``:
    a local monitor knows it, a remote one was told by the collector)."""
    return monitor.sort_name()


def series_peak(series) -> float:
    """The highest value any of ``series`` holds (0 when they're empty)."""
    return max((v for s in series if s is not None for v in s.values if v is not None),
               default=0.0)


BLUETOOTH_MIN_TOP = 1e4            # Bluetooth traffic's smallest scale, B/s


def summary_for(monitor, settings) -> Optional[SidebarSummary]:
    """Usage, detail line, chart series and facts of ``monitor``'s entry."""
    snap = monitor.latest
    history = monitor.history
    kind = monitor.info.kind
    base = Base(settings.get("base"))
    temperature = TemperatureUnit(settings.get("temperature-unit"))
    if kind == DeviceKind.NETWORK:
        series = [history.series("rx"), history.series("tx")]      # receive, send
        if snap is None:
            return SidebarSummary(series=series, max_value=network_top(None, 0.0))
        bits = settings.get("network-bits")
        # receive and send share one top: the link speed, or a step above
        # the busiest moment shown
        top = network_top(snap.link_speed_mbps, series_peak(series))
        return SidebarSummary(None, f"↓ {format_rate(snap.rx_bps, base, bits)}",
                              f"↑ {format_rate(snap.tx_bps, base, bits)}",
                              series, max_value=top, max_unit="B/s")
    if kind == DeviceKind.BLUETOOTH:
        # what the adapter receives and sends, from a floor that keeps a
        # quiet link low; its text stays what's connected and the battery
        series = [history.series("rx"), history.series("tx")]
        top = network_top(None, max(BLUETOOTH_MIN_TOP, series_peak(series)))
        if snap is None:
            return SidebarSummary(series=series, max_value=top)
        return SidebarSummary(snap.usage, snap.usage_text, snap.detail_text, series,
                              max_value=top, max_unit="B/s")
    series = [s for s in (history.series("usage"),) if s is not None]
    if snap is None:
        return SidebarSummary(series=series)
    summary = SidebarSummary(snap.usage, snap.usage_text, snap.detail_text, series)
    if kind == DeviceKind.CPU:
        summary.facts = device_facts(getattr(snap, "temperature_c", None), temperature)
    elif kind == DeviceKind.GPU and getattr(snap, "summary", None) is not None:
        s = snap.summary
        summary.facts = device_facts(s.temperature_c, temperature, s.memory_used,
                                     s.memory_total, base)
    return summary

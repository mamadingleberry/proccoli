"""Bluetooth devices as sidebar entries beneath their adapter.

The adapter's reading lists its connected devices, each with a key (a
keyed hash of its address, never the address itself). Each device with a
key gets an entry and a page while it's connected; the page reads the
adapter's monitor, picking out its own device and battery line, so the
recorder needs nothing new. ``DeviceEntries`` follows one adapter and
says which entries to add and remove; the window builds and drops the
pages. Display-free, so it's tested without a display.
"""

from __future__ import annotations

from typing import Callable, Optional

from mamadingleberry_app.core.units import format_percent
from ..devices.bluetooth import BATTERY_PREFIX, BluetoothDevice
from .page import SidebarSummary

DEVICE_INFIX = "-device-"


def device_page_id(adapter_id: str, key: str) -> str:
    """The page ID of a device beneath ``adapter_id``: the same from one
    run to the next, since the key is."""
    return f"{adapter_id}{DEVICE_INFIX}{key}"


def device_subtitle(device: BluetoothDevice) -> str:
    """Its kind, and the audio codec when there is one ("Headphones · AAC")."""
    return f"{device.kind} · {device.codec}" if device.codec else device.kind


def connected(snapshot) -> dict[str, BluetoothDevice]:
    """``{key: device}`` of the devices that get an entry: connected, with
    a key (a device BlueZ gives no address has none)."""
    if snapshot is None:
        return {}
    return {d.key: d for d in getattr(snapshot, "devices", []) if d.key}


def battery_series(history, key: str):
    """The device's battery line in the adapter's history, or None."""
    return history.series(f"{BATTERY_PREFIX}{key}")


def device_state(device: BluetoothDevice) -> str:
    """What it's doing: *Playing* while its audio link sends sound,
    otherwise *Connected*. The kernel counts traffic per adapter, not per
    device, so this is the most a device's entry can say about its link."""
    return "Playing" if device.playing else "Connected"


def device_summary(device: Optional[BluetoothDevice], series) -> SidebarSummary:
    """A device's entry: its battery as the meter and chart, then its codec
    and *Playing* ("80 % · AAC · Playing"); with no battery, *Playing* or
    *Connected*, then its codec ("Playing · SBC"). The kind fills in where
    there's nothing else to say ("92 % · Keyboard"); the entry's icon shows
    it too, so a narrow sidebar keeps the line short. ``device`` None: not
    in the latest reading."""
    lines = [series] if series is not None else []
    if device is None:
        return SidebarSummary(series=lines)
    if device.battery is None:
        return SidebarSummary(None, device_state(device), device.codec or device.kind)
    detail = " · ".join(p for p in (device.codec, "Playing" if device.playing else "") if p)
    return SidebarSummary(device.battery, format_percent(device.battery),
                          detail or device.kind, lines)


class DeviceEntries:
    """Which device entries one adapter has: on each of the adapter's
    readings, ``add(device)`` for a device that connected and
    ``remove(page_id)`` for one that went."""

    def __init__(self, monitor, add: Callable[[BluetoothDevice], None],
                 remove: Callable[[str], None]) -> None:
        self.monitor = monitor
        self.adapter_id = monitor.info.id
        self._add = add
        self._remove = remove
        self.shown: dict[str, str] = {}             # key -> page ID
        self._handler = monitor.connect("updated", lambda _m, snap: self.sync(snap))
        self.sync(monitor.latest)

    def sync(self, snapshot) -> None:
        devices = connected(snapshot)
        for key in [k for k in self.shown if k not in devices]:
            self._remove(self.shown.pop(key))
        for key, device in devices.items():
            if key not in self.shown:
                self.shown[key] = device_page_id(self.adapter_id, key)
                self._add(device)

    def detach(self) -> None:
        """Stop following the adapter; its entries stay."""
        if self._handler is not None:
            self.monitor.disconnect(self._handler)
            self._handler = None

    def close(self) -> None:
        """Stop following the adapter and remove every entry."""
        self.detach()
        for page_id in self.shown.values():
            self._remove(page_id)
        self.shown.clear()



def summary_of(monitor, key: str) -> SidebarSummary:
    """A device's entry from the adapter's monitor alone (a page not
    built yet, in Lightweight Mode, shows the same)."""
    return device_summary(connected(monitor.latest).get(key),
                          battery_series(monitor.history, key))


class AdapterDevices:
    """The device entries of every adapter, for the window: it follows
    each adapter (``follow``), forgets one that's gone (``forget``), and
    adds or removes them all when nesting is turned on or off (``sync``).
    Everything it does to the window is passed in: ``build(monitor,
    device)`` makes a page, ``add_page`` and ``remove_page`` put it in and
    take it out, ``enabled()`` says whether devices nest, ``showing()``
    is the page on screen and ``select(page_id)`` shows another."""

    def __init__(self, build: Callable, add_page: Callable, remove_page: Callable[[str], None],
                 enabled: Callable[[], bool], showing: Callable[[], Optional[str]],
                 select: Callable[[str], object]) -> None:
        self.build = build
        self.add_page = add_page
        self.remove_page = remove_page
        self.enabled = enabled
        self.showing = showing
        self.select = select
        self.monitors: dict[str, object] = {}        # adapter page ID -> monitor
        self.entries: dict[str, DeviceEntries] = {}

    def follow(self, monitor) -> None:
        """A new adapter, or a new monitor for one (*Try Again*)."""
        adapter_id = monitor.info.id
        self._close(adapter_id)
        self.monitors[adapter_id] = monitor
        self.sync()

    def forget(self, adapter_id: str) -> None:
        self._close(adapter_id)
        self.monitors.pop(adapter_id, None)

    def sync(self) -> None:
        on = self.enabled()
        for adapter_id, monitor in self.monitors.items():
            if on and adapter_id not in self.entries:
                self.entries[adapter_id] = DeviceEntries(
                    monitor, lambda d, m=monitor: self.add_page(self.build(m, d)),
                    lambda page_id, a=adapter_id: self._remove(page_id, a))
            elif not on:
                self._close(adapter_id)

    def detach(self) -> None:
        """Stop following every adapter, leaving the pages (the window is
        closing and shuts them down itself)."""
        for entries in self.entries.values():
            entries.detach()
        self.entries.clear()

    def _close(self, adapter_id: str) -> None:
        entries = self.entries.pop(adapter_id, None)
        if entries is not None:
            entries.close()

    def _remove(self, page_id: str, adapter_id: str) -> None:
        if self.showing() == page_id:
            self.select(adapter_id)      # a device that went: back to its adapter
        self.remove_page(page_id)

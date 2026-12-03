"""A connected Bluetooth device's page, beneath its adapter in the
sidebar: its battery over time, then whether it's playing sound, what
kind of device it is and the audio codec it uses. It reads the adapter's monitor and picks out its own
device (``ui.bluetooth_devices``)."""

from __future__ import annotations

from typing import Optional

from mamadingleberry_app.core.units import format_percent
from ...devices.bluetooth import BATTERY_PREFIX, BluetoothDevice, BluetoothMonitor
from ..bluetooth_devices import battery_series, device_page_id, device_state, summary_of
from ..page import PageKind, SidebarSummary
from mamadingleberry_app.ui.widgets.info_row import InfoRow
from .device import DevicePage


class BluetoothDevicePage(DevicePage):
    def __init__(self, monitor: BluetoothMonitor, settings, device: BluetoothDevice) -> None:
        super().__init__(monitor, settings, PageKind.BLUETOOTH,
                         sort_name=f"{monitor.sort_name()} {device.name.casefold()}",
                         title=device.name, page_id=device_page_id(monitor.info.id, device.key),
                         icon_name=device.icon, description="")
        self.parent_id = monitor.info.id
        self.key = device.key
        self.device: Optional[BluetoothDevice] = device
        self.battery_section = self.add_section("Battery")
        self.battery = self.graph_box(self.battery_section, "Battery",
                                      [(f"{BATTERY_PREFIX}{device.key}", "%")])
        details = self.add_section("Device")
        self.state_row = InfoRow("State")
        self.kind_row = InfoRow("Kind")
        self.codec_row = InfoRow("Audio Codec")
        self.adapter_row = InfoRow("Adapter", monitor.info.properties.get("Device"))
        for row in (self.state_row, self.kind_row, self.codec_row, self.adapter_row):
            details.add(row)
        self.update_labels(monitor.latest)

    def _find(self, snap) -> Optional[BluetoothDevice]:
        return next((d for d in getattr(snap, "devices", []) if d.key == self.key), None)

    def update_labels(self, snap) -> None:
        found = self._find(snap) if snap is not None else None
        if found is not None:
            self.device = found
        device = found or self.device
        self.battery_section.set_visible(device.battery is not None
                                         or battery_series(self.monitor.history, self.key)
                                         is not None)
        self.battery.set_info(format_percent(device.battery)
                              if found is not None and device.battery is not None else "–")
        self.state_row.set_value(device_state(device) if found is not None else "Not Connected")
        self.kind_row.set_value(device.kind)
        self.codec_row.set_value(device.codec)          # hidden when there's none

    def sidebar_summary(self) -> Optional[SidebarSummary]:
        return summary_of(self.monitor, self.key)

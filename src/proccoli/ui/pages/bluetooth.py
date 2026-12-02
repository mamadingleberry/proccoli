"""Bluetooth page: whether the adapter is on, then its connected devices
(kind, battery, audio codec), then the adapter's properties. Nothing is
graphed: the rows change as devices come and go."""

from __future__ import annotations

from gi.repository import Adw, Gtk

from ...core.units import format_percent
from ...devices.bluetooth import BluetoothDevice, BluetoothMonitor, BluetoothSnapshot
from ..page import PageKind
from ..widgets.info_row import InfoRow
from .device import DevicePage


def adapter_state(snap: BluetoothSnapshot) -> str:
    if not snap.powered:
        return "Off"
    return "On, visible to nearby devices" if snap.discoverable else "On"


def device_subtitle(device: BluetoothDevice) -> str:
    return f"{device.kind} · {device.codec}" if device.codec else device.kind


class BluetoothPage(DevicePage):
    has_graphs = False               # the graph toolbar's items don't apply

    def __init__(self, monitor: BluetoothMonitor, settings) -> None:
        super().__init__(monitor, settings, PageKind.BLUETOOTH)
        adapter = self.add_section("Adapter")
        self.state = InfoRow("State")
        adapter.add(self.state)
        self.devices = self.add_section("Connected Devices")
        self.empty = Adw.ActionRow(title="No Devices Connected", activatable=False)
        self.empty.add_css_class("dim-label")
        self.devices.add(self.empty)
        self.device_rows: list[Adw.ActionRow] = []
        self._shown: tuple = ()
        self.add_properties(monitor.info.properties)

    def update_labels(self, snap: BluetoothSnapshot) -> None:
        self.state.set_value(adapter_state(snap))
        shown = tuple((d.name, d.kind, d.icon, d.battery, d.codec) for d in snap.devices)
        if shown == self._shown:
            return
        self._shown = shown
        for row in self.device_rows:
            self.devices.remove(row)
        self.device_rows = [self._row(d) for d in snap.devices]
        for row in self.device_rows:
            self.devices.add(row)
        self.empty.set_visible(not snap.devices)

    @staticmethod
    def _row(device: BluetoothDevice) -> Adw.ActionRow:
        row = Adw.ActionRow(title=device.name, subtitle=device_subtitle(device),
                            use_markup=False, activatable=False)
        row.add_prefix(Gtk.Image.new_from_icon_name(device.icon))
        if device.battery is not None:
            battery = Gtk.Label(label=format_percent(device.battery))
            battery.add_css_class("numeric")
            battery.set_tooltip_text("Battery")
            row.add_suffix(battery)
        return row

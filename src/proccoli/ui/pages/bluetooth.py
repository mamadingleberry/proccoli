"""Bluetooth page: the adapter's traffic, its devices' batteries over
time, whether the adapter is on, its connected devices (kind, battery,
audio codec), then its properties."""

from __future__ import annotations

from gi.repository import Adw, Gtk

from ...core.units import format_percent, format_rate
from ...devices.bluetooth import BluetoothDevice, BluetoothMonitor, BluetoothSnapshot
from ..axes import network_top
from ..page import PageKind
from ..summaries import series_peak
from ..widgets.info_row import InfoRow
from .device import DevicePage

MIN_TOP = 1e4                      # the traffic graphs' smallest scale, B/s


def adapter_state(snap: BluetoothSnapshot) -> str:
    if not snap.powered:
        return "Off"
    return "On, visible to nearby devices" if snap.discoverable else "On"


def device_subtitle(device: BluetoothDevice) -> str:
    return f"{device.kind} · {device.codec}" if device.codec else device.kind


class BluetoothPage(DevicePage):
    RATES_IN_BITS = True             # the hover box follows the bits preference

    def __init__(self, monitor: BluetoothMonitor, settings) -> None:
        super().__init__(monitor, settings, PageKind.BLUETOOTH)
        traffic = self.add_section("Traffic")
        self.receiving = self.graph_box(traffic, "Receiving", [("rx", "B/s")],
                                        max_value=None, min_max=MIN_TOP)
        self.sending = self.graph_box(traffic, "Sending", [("tx", "B/s")],
                                      max_value=None, min_max=MIN_TOP, color_offset=1)
        self.battery_section = self.add_section("Batteries")
        self.batteries = self.add_legend_chart(self.battery_section, "Battery")
        self.battery_section.set_visible(False)
        self.battery_names: dict[str, str] = {}    # battery reading -> device name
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

    def _rate(self, bps) -> str:
        return format_rate(bps, self.base, bits=self.network_bits) if bps is not None else "–"

    def update_labels(self, snap: BluetoothSnapshot) -> None:
        self._update_traffic(snap)
        self._update_batteries(snap)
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

    def _update_traffic(self, snap: BluetoothSnapshot) -> None:
        history = self.monitor.history
        top = network_top(None, max(MIN_TOP, series_peak([history.series("rx"),
                                                          history.series("tx")])))
        for box in (self.receiving, self.sending):
            if box.graph.max_value != top:
                box.graph.set_max(top)
        self.receiving.set_info(self._rate(snap.rx_bps))
        self.sending.set_info(self._rate(snap.tx_bps))

    def _update_batteries(self, snap: BluetoothSnapshot) -> None:
        """A line for each device seen with a battery since the page
        opened, named as the device is."""
        for d in snap.devices:
            if d.battery_name:
                self.battery_names[d.battery_name] = d.name
        history = self.monitor.history
        lines = sorted((name.casefold(), reading) for reading, name in self.battery_names.items()
                       if history.series(reading) is not None)
        series = [history.series(reading) for _, reading in lines]
        self.battery_section.set_visible(bool(series))
        if not series:
            return
        self.batteries.set_lines(series, [self.battery_names[r] for _, r in lines])
        self.batteries.set_values([format_percent(s.values[-1]) if s.values and
                                   s.values[-1] is not None else "–" for s in series])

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

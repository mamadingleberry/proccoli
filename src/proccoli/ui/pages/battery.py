"""Battery page: in sections, the charge, then the power draw, then the
battery's state, health and details."""

from __future__ import annotations

from mamadingleberry_app.core.units import format_percent, format_power
from ...devices.battery import BatteryMonitor, BatterySnapshot
from ..page import PageKind
from mamadingleberry_app.ui.widgets.info_row import InfoRow
from .device import DevicePage


class BatteryPage(DevicePage):
    def __init__(self, monitor: BatteryMonitor, settings) -> None:
        super().__init__(monitor, settings, PageKind.BATTERY)
        charge = self.add_section("Charge")
        self.charge = self.graph_box(charge, "Charge", [("usage", "%")])
        self.power_section = power = self.add_section("Power")
        self.power = self.graph_box(power, "Power Usage", [("power", "W")], max_value=None,
                                    min_max=10.0, color_offset=1)
        # The state with the details, below the graphs, so they share the page.
        self.state = InfoRow("State")
        self.add_properties(monitor.info.properties).add(self.state)

    def update_labels(self, snap: BatterySnapshot) -> None:
        self.charge.set_info(format_percent(snap.charge))
        self.power_section.set_visible(snap.power_w is not None)
        self.power.set_visible(snap.power_w is not None)
        if snap.power_w is not None:
            self.power.set_info(format_power(snap.power_w))
        self.state.set_value(snap.state)

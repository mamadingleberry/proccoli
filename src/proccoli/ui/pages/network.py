"""Network page: in sections, the receive and send speeds with their
totals, then the interface's properties."""

from __future__ import annotations

from mamadingleberry_app.core.units import format_bytes, format_rate
from mamadingleberry_app.core.axes import network_top
from ..summaries import series_peak
from ...devices.network import NetworkMonitor, NetworkSnapshot
from ..page import PageKind
from mamadingleberry_app.ui.widgets.info_row import InfoRow
from .device import DevicePage


class NetworkPage(DevicePage):
    RATES_IN_BITS = True             # the hover box follows the bits preference

    def __init__(self, monitor: NetworkMonitor, settings) -> None:
        super().__init__(monitor, settings, PageKind.NETWORK)
        usage = self.add_section("Traffic")
        self.receiving = self.graph_box(usage, "Receiving", [("rx", "B/s")],
                                        max_value=None, min_max=1e5)
        self.sending = self.graph_box(usage, "Sending", [("tx", "B/s")],
                                      max_value=None, min_max=1e5, color_offset=1)
        self.total_rx = InfoRow("Total Received")
        self.total_tx = InfoRow("Total Sent")
        usage.add(self.total_rx)
        usage.add(self.total_tx)
        self.add_properties({**monitor.info.properties, "Network Name": "",
                             "Link Speed": ""})

    def _rate(self, bps: float) -> str:
        return format_rate(bps, self.base, bits=self.network_bits)

    def update_labels(self, snap: NetworkSnapshot) -> None:
        # receiving and sending share the sidebar's top: the link speed, or
        # a step above the busiest moment shown
        series = [self.monitor.history.series("rx"), self.monitor.history.series("tx")]
        top = network_top(snap.link_speed_mbps, series_peak(series))
        for box in (self.receiving, self.sending):
            if box.graph.max_value != top:
                box.graph.set_max(top)
        self.receiving.set_info(self._rate(snap.rx_bps))
        self.sending.set_info(self._rate(snap.tx_bps))
        self.total_rx.set_value(format_bytes(snap.total_rx, self.base))
        self.total_tx.set_value(format_bytes(snap.total_tx, self.base))
        self.property_rows["Network Name"].set_value(snap.network_name)
        self.property_rows["Link Speed"].set_value(
            f"{snap.link_speed_mbps:g} Mbit/s" if snap.link_speed_mbps else None)

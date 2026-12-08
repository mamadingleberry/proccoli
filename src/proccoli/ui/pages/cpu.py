"""Processor page, in sections: total usage or one chart of every
logical CPU (with a legend), then temperature, then properties."""

from __future__ import annotations

from gi.repository import Adw, Gtk

from mamadingleberry_app.core.units import (format_duration, format_frequency, format_percent,
                           format_temperature)
from mamadingleberry_app.core.settings import is_pinned
from ...devices.cpu import CpuMonitor, CpuSnapshot, busiest_thread
from ..page import PageKind
from ..toolbar_items import SHOW_SETTING, toolbar_shown
from mamadingleberry_app.ui.widgets.section import ListSection
from .device import DevicePage


class CpuPage(DevicePage):
    def __init__(self, monitor: CpuMonitor, settings) -> None:
        super().__init__(monitor, settings, PageKind.CPU)
        self.thread_names: list[str] = []

        # The toolbar's Logical CPUs switch, here only while there's no
        # toolbar (Show Toolbar off, Lightweight Mode), so there's one.
        self.options = options = self.add_section("Options")
        self.logical_switch = Adw.SwitchRow(title="Show Usages of Logical CPUs")
        options.add(self.logical_switch)
        options.set_visible(not toolbar_shown(settings))
        self.track(settings, settings.connect_changed(
            SHOW_SETTING, lambda *_: options.set_visible(not toolbar_shown(settings))))
        settings.bind("show-logical-cpus", self.logical_switch, "active")
        if is_pinned(settings, "show-logical-cpus"):
            self.logical_switch.set_sensitive(False)
            self.logical_switch.set_subtitle("Off in Lightweight Mode")

        # Total usage, or one chart with a line per logical CPU and a legend
        # (it replaced a grid of small graphs).
        self.usage_stack = Gtk.Stack(vhomogeneous=False, interpolate_size=True)
        total_group = ListSection("Usage")
        self.total = self.graph_box(total_group, "Total Usage", [("usage", "%")])
        self.usage_stack.add_named(total_group, "total")
        logical_group = ListSection("Usage")
        # A reusable LegendChart: one line per CPU, the legend in its
        # card, chart and legend fitted into the total chart's area.
        self.threads = self.add_legend_chart(logical_group, "Usage per Logical CPU")
        self.legend = self.threads.legend
        self.usage_stack.add_named(logical_group, "logical")
        self.box.append(self.usage_stack)
        self.track(settings, settings.connect_changed(
            "show-logical-cpus", lambda _k, v: self._show_logical(v)))
        self._show_logical(settings.get("show-logical-cpus"))

        self.sensors = self.add_section("Sensors")
        self.temperature = self.graph_box(self.sensors, "Temperature",
                                          [("temperature", "°C")], max_value=None,
                                          min_max=100.0)
        self.sensors.set_visible(monitor.temperature_path is not None)

        self.add_properties({**monitor.info.properties, "Uptime": ""})
        self._ensure_threads()

    def _show_logical(self, show: bool) -> None:
        self.usage_stack.set_visible_child_name("logical" if show else "total")
        self.refit()                    # the other chart takes the same area

    def fit_key(self) -> tuple:
        # Which chart shows (the legend's height is in the base's key).
        return (*super().fit_key(), self.usage_stack.get_visible_child_name())

    def _ensure_threads(self) -> None:
        """One line and one legend item per logical CPU (known after the
        first sample)."""
        count = len(self.monitor.thread_names())
        if count == len(self.thread_names):
            return
        self.thread_names = [f"CPU {i}" for i in range(count)]
        self.threads.set_lines([self.monitor.history.define(f"cpu{i}", "%")
                                for i in range(count)], self.thread_names)

    def update_labels(self, snap: CpuSnapshot) -> None:
        self._ensure_threads()
        info = format_percent(snap.usage)
        if snap.frequency_hz:
            info += f" · {format_frequency(snap.frequency_hz)}"
        self.total.set_info(info)
        self.threads.set_values([format_percent(v) for v in snap.per_thread])
        info = f"{len(self.thread_names)} logical CPUs"
        busiest = busiest_thread(snap.per_thread)
        if busiest is not None:
            index, value = busiest
            info += f" · busiest: CPU {index}, {format_percent(value)}"
        self.threads.set_info(info)
        if snap.temperature_c is not None:
            self.temperature.set_info(format_temperature(snap.temperature_c,
                                                         self.temperature_unit))
        if snap.uptime_s is not None:
            self.property_rows["Uptime"].set_value(format_duration(snap.uptime_s))

"""Sidebar groups in the window: a group entry and page per kind, its
devices beneath it, collapsing and moving."""

from __future__ import annotations

import os
import sys
import unittest
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(__file__))
import helpers  # noqa: E402,F401 (sets sys.path)

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, Gtk  # noqa: E402

from proccoli.core.settings import Settings  # noqa: E402
from mamadingleberry_app.core.units import Base  # noqa: E402
from proccoli.ui.pages.group import TOTALS, total_text  # noqa: E402
from proccoli.ui.page import PageKind  # noqa: E402

HAVE_DISPLAY = os.environ.get("PROCCOLI_UI_TESTS") == "1" and Gtk.init_check()


@dataclass
class Net:
    rx_bps: float
    tx_bps: float


class TotalTextTest(unittest.TestCase):
    def test_network_adds_up_download_and_upload(self):
        text = total_text([Net(1000, 200), Net(500, 300)], TOTALS[PageKind.NETWORK])
        self.assertEqual(text, "↓ 1.5 kB/s · ↑ 500 B/s")

    def test_binary_units(self):
        text = total_text([Net(2048, 0)], TOTALS[PageKind.NETWORK], Base.BINARY)
        self.assertTrue(text.startswith("↓ 2.0 KiB/s"), text)

    def test_nothing_to_add(self):
        self.assertEqual(total_text([], TOTALS[PageKind.NETWORK]), "")

    def test_percentages_are_never_added(self):
        self.assertNotIn(PageKind.GPU, TOTALS)


class MeterFractionTest(unittest.TestCase):
    """How full a device's bar is on a collapsed group."""

    def summary(self, **kw):
        from proccoli.ui.page import SidebarSummary
        return SidebarSummary(**kw)

    def test_a_percentage(self):
        from proccoli.ui.pages.group import meter_fraction
        self.assertEqual(meter_fraction(self.summary(usage=42.0)), 0.42)
        self.assertEqual(meter_fraction(self.summary(usage=120.0)), 1.0)

    def test_a_network_connection_gets_no_bar(self):
        """Two speeds and no "full": a bar would mean nothing."""
        from mamadingleberry_app.core.history import Series
        from proccoli.ui.pages.group import meter_fraction
        rx, tx = Series("rx", "B/s", 5), Series("tx", "B/s", 5)
        rx.values.append(25_000.0)
        tx.values.append(50_000.0)
        summary = self.summary(usage=None, series=[rx, tx], max_value=125_000.0)
        self.assertIsNone(meter_fraction(summary))

    def test_nothing_to_show(self):
        from proccoli.ui.pages.group import meter_fraction
        self.assertIsNone(meter_fraction(None))
        self.assertIsNone(meter_fraction(self.summary(usage=None, max_value=None)))


def menu_labels(menu) -> list:
    """Every item's label in ``menu`` and its sections."""
    from gi.repository import GLib
    out = []
    for i in range(menu.get_n_items()):
        label = menu.get_item_attribute_value(i, "label", GLib.VariantType("s"))
        if label is not None:
            out.append(label.get_string())
        section = menu.get_item_link(i, "section")
        if section is not None:
            out += menu_labels(section)
    return out


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class WindowGroupsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Adw.init()
        cls.app = Adw.Application(flags=Gio.ApplicationFlags.NON_UNIQUE)
        cls.app.register(None)

    def make(self):
        from helpers import make_context
        from proccoli.ui.window import MainWindow
        self.settings = Settings.for_tests()
        ctx = make_context(self, demo=True, settings=self.settings)
        self.ticker = ctx.ticker
        ctx.start()
        win = MainWindow(self.app, ctx)
        self.addCleanup(win.destroy)
        return win

    def test_two_gpus_are_one_group_with_its_own_page(self):
        win = self.make()
        sidebar = win.sidebar
        self.assertEqual(sidebar.group_of(), {"gpu-demo": "group-gpu",
                                              "gpu-demo-amd": "group-gpu"})
        group = win.page("group-gpu")
        self.assertTrue(group.is_group)
        self.assertEqual(group.order(), ["gpu-demo", "gpu-demo-amd"])  # a card per GPU
        self.assertEqual(group.description, "2 GPUs")
        self.assertTrue(sidebar.items["gpu-demo"].nested)
        self.assertGreater(sidebar.items["gpu-demo"].get_child().get_margin_start(), 0)
        self.assertFalse(sidebar.items["cpu"].nested)

    def test_a_kind_can_be_left_ungrouped_and_grouped_again(self):
        win = self.make()
        sidebar = win.sidebar
        sidebar.toggle_group("group-gpu")                        # collapsed: remembered
        win.select_page("group-gpu")
        self.settings.set("sidebar-grouped-kinds", ["drive", "network", "battery"])
        self.assertNotIn("group-gpu", win.containers)            # no group page
        self.assertNotIn("group-gpu", sidebar.items)
        self.assertEqual(sidebar.group_of(), {})
        self.assertFalse(sidebar.items["gpu-demo"].nested)
        self.assertTrue(sidebar.items["gpu-demo"].get_visible())  # not hidden by the collapse
        self.assertNotEqual(win.visible_page_id(), "group-gpu")
        order = sidebar.order()
        self.assertEqual(order[order.index("gpu-demo") - 1], "memory")   # where the group was
        self.settings.set("sidebar-grouped-kinds", ["gpu", "drive", "network", "battery"])
        self.assertIn("group-gpu", win.containers)
        self.assertEqual(sidebar.group_of(), {"gpu-demo": "group-gpu",
                                              "gpu-demo-amd": "group-gpu"})
        self.assertFalse(sidebar.items["group-gpu"].expanded)    # still collapsed

    def test_the_overview_keeps_a_card_per_device(self):
        win = self.make()
        self.assertNotIn("group-gpu", win.overview.order())
        self.assertIn("gpu-demo", win.overview.order())

    def test_collapsing_hides_the_devices_and_is_remembered(self):
        win = self.make()
        sidebar = win.sidebar
        sidebar.items["group-gpu"].expander.emit("clicked")
        self.assertEqual(list(self.settings.get("sidebar-collapsed-groups")), ["group-gpu"])
        self.assertFalse(sidebar.items["gpu-demo"].get_visible())
        self.assertFalse(sidebar.items["group-gpu"].expanded)
        sidebar.toggle_group("group-gpu")
        self.assertTrue(sidebar.items["gpu-demo-amd"].get_visible())

    def test_a_device_moves_only_within_its_group(self):
        win = self.make()
        sidebar = win.sidebar
        sidebar.move("gpu-demo-amd", -1)
        order = sidebar.order()
        self.assertEqual(order[order.index("group-gpu"):][:3],
                         ["group-gpu", "gpu-demo-amd", "gpu-demo"])
        sidebar.move("gpu-demo-amd", -1)                     # already first
        self.assertEqual(sidebar.order(), order)

    def test_a_group_moves_with_its_devices(self):
        win = self.make()
        win.sidebar.move("group-gpu", -1)                    # above Memory
        order = win.sidebar.order()
        self.assertEqual(order[3:8], ["cpu", "group-gpu", "gpu-demo", "gpu-demo-amd", "memory"])

    def test_go_to_indents_a_groups_devices(self):
        from proccoli.ui.navigation import menu_targets
        win = self.make()
        labels = dict((target, label) for label, target in menu_targets(win.navigation.goto_menu))
        self.assertTrue(labels["gpu-demo"].startswith(" "))
        self.assertFalse(labels["group-gpu"].startswith(" "))

    def meters(self, item):
        """Each device's chart (a row: its name above it)."""
        out, child = [], item.member_bars.get_first_child()
        while child is not None:
            out.append(child.get_last_child())
            child = child.get_next_sibling()
        return out

    def bars(self, item):
        return [m.progress for m in self.meters(item)]

    def test_a_collapsed_groups_devices_follow_the_graph_type(self):
        from mamadingleberry_app.ui.widgets.meter import MeterType
        win = self.make()
        group = win.sidebar.items["group-gpu"]
        self.ticker.tick_now()
        win.sidebar.toggle_group("group-gpu")
        meters = self.meters(group)
        self.assertEqual([m.meter_type for m in meters], [MeterType.GRAPH] * 2)
        intel = win.sidebar.items["gpu-demo"].page.sidebar_summary()
        self.assertEqual(meters[0].graph.series, intel.series)        # the device's own line
        # Each device has its chart: the group draws none of its own.
        self.assertFalse(group.has_meter and group.meter.get_visible())
        self.settings.set("sidebar-meter-type", "progress-bar")
        self.assertEqual([m.meter_type for m in self.meters(group)],
                         [MeterType.PROGRESS_BAR] * 2)
        # Each bar keeps its device's color, though it was colored
        # before it was in the window.
        for bar in self.bars(group):
            self.assertTrue(any(c.startswith("entry-color-") for c in bar.get_css_classes()))
        intel_meter = win.sidebar.items["gpu-demo"].meter
        self.assertTrue(any(c.startswith("entry-color-") for c in intel_meter.progress.get_css_classes()))
        self.assertFalse(group.has_meter and group.meter.get_visible())

    def test_without_device_bars_a_groups_graph_has_every_device(self):
        win = self.make()
        sidebar = win.sidebar
        self.settings.set("sidebar-collapsed-meters", False)
        self.ticker.tick_now()
        sidebar.toggle_group("group-gpu")
        group = sidebar.items["group-gpu"]
        self.assertTrue(group.meter.get_visible())
        graph = group.meter.graph
        self.assertEqual(len(graph.series), 2)                        # both GPUs, not the first
        colors = [sidebar.items[d].entry_color for d in ("gpu-demo", "gpu-demo-amd")]
        self.assertEqual(graph.series_entries, colors)                # each in its entry's color
        self.settings.set("sidebar-meter-type", "progress-bar")      # no single percentage
        self.assertFalse(group.meter.get_visible())

    def test_a_collapsed_group_shows_a_bar_per_device(self):
        win = self.make()
        group = win.sidebar.items["group-gpu"]
        self.ticker.tick_now()
        self.assertFalse(group.member_bars.get_visible())        # expanded: no bars
        win.sidebar.toggle_group("group-gpu")
        bars = self.bars(group)
        self.assertEqual(len(bars), 2)                            # two GPUs
        self.assertTrue(group.member_bars.get_visible())
        first = win.sidebar.items["gpu-demo"].entry_color
        self.assertIn(f"entry-color-{first}", bars[0].get_css_classes())
        self.assertIn("Demo Intel Graphics", self.meters(group)[0].get_tooltip_text())
        self.settings.set("sidebar-collapsed-meters", False)     # the preference
        self.assertFalse(group.member_bars.get_visible())
        self.settings.set("sidebar-collapsed-meters", True)
        win.sidebar.toggle_group("group-gpu")                    # expanded again
        self.assertFalse(group.member_bars.get_visible())

    def test_each_group_turns_its_own_bars_on_and_off(self):
        win = self.make()
        sidebar = win.sidebar
        self.ticker.tick_now()
        sidebar.toggle_group("group-gpu")
        gpus = sidebar.items["group-gpu"]
        self.assertTrue(gpus.member_bars.get_visible())
        labels = menu_labels(sidebar.row_menu("group-gpu"))
        self.assertIn("Show Device Bars When Collapsed", labels)
        self.assertIn("Show Device Names Above Bars", labels)
        actions = sidebar.row_actions("group-gpu")
        actions.change_action_state("show-device-bars", __import__("gi").repository.GLib.Variant.new_boolean(False))
        self.assertFalse(gpus.member_bars.get_visible())               # this group only
        self.assertEqual(list(self.settings.get("sidebar-group-bars-hidden")), ["group-gpu"])
        sidebar.set_group_bars("group-gpu", True)
        self.assertTrue(gpus.member_bars.get_visible())

    def test_the_option_for_every_group_still_wins(self):
        win = self.make()
        sidebar = win.sidebar
        self.settings.set("sidebar-collapsed-meters", False)
        self.assertFalse(sidebar.group_bars_shown("group-gpu"))
        sidebar.set_group_bars("group-gpu", True)                       # asked for one
        self.assertTrue(self.settings.get("sidebar-collapsed-meters"))
        self.assertTrue(sidebar.group_bars_shown("group-gpu"))

    def test_a_device_has_no_bars_item(self):
        win = self.make()
        labels = menu_labels(win.sidebar.row_menu("gpu-demo"))
        self.assertNotIn("Show Device Bars When Collapsed", labels)
        self.assertNotIn("Show Device Names Above Bars", labels)

    def test_names_above_the_bars_turn_on_and_off_per_group(self):
        from gi.repository import GLib
        win = self.make()
        sidebar = win.sidebar
        self.ticker.tick_now()
        sidebar.toggle_group("group-gpu")
        row = sidebar.items["group-gpu"].member_bars.get_first_child()
        name, bar = row.get_first_child(), row.get_last_child().progress
        self.assertEqual(name.get_label(), "Demo Intel Graphics")     # the device's own name
        self.assertTrue(name.get_visible())
        sidebar.row_actions("group-gpu").change_action_state(
            "show-device-names", GLib.Variant.new_boolean(False))
        self.assertFalse(name.get_visible())
        self.assertTrue(bar.get_visible())                              # the bar stays
        self.assertEqual(list(self.settings.get("sidebar-group-bar-names-hidden")), ["group-gpu"])

    def test_the_group_preferences_page_has_the_switch(self):
        from proccoli.ui.dialogs.preferences import PreferencesDialog
        win = self.make()
        dialog = PreferencesDialog(self.settings, sidebar=win.sidebar)
        page = dialog.open_entry("group-gpu")
        self.assertIsNotNone(page.device_bars)
        page.device_bars.set_active(False)
        self.assertFalse(win.sidebar.group_bars_shown("group-gpu"))
        page.device_names.set_active(False)
        self.assertFalse(win.sidebar.group_bar_names_shown("group-gpu"))
        win.sidebar.set_group_bars("group-gpu", True)                  # from the menu
        self.assertTrue(page.device_bars.get_active())
        self.assertIsNone(dialog.open_entry("gpu-demo").device_bars)   # devices: none
        dialog.emit("closed")

    def test_the_group_goes_with_its_last_device(self):
        win = self.make()
        self.settings.set("sidebar-group-single-devices", True)
        win._on_device_removed("gpu-demo")
        self.assertIn("group-gpu", win.containers)
        win._on_device_removed("gpu-demo-amd")
        self.assertNotIn("group-gpu", win.containers)

    def test_a_single_device_stands_on_its_own(self):
        """With one GPU left, it's a top-level entry where the group was;
        with a second one again, the group comes back."""
        win = self.make()
        sidebar = win.sidebar
        win.select_page("group-gpu")
        win._on_device_removed("gpu-demo")
        self.assertNotIn("group-gpu", win.containers)
        self.assertNotIn("group-gpu", sidebar.items)
        self.assertEqual(sidebar.group_of(), {})
        self.assertFalse(sidebar.items["gpu-demo-amd"].nested)
        self.assertNotEqual(win.visible_page_id(), "group-gpu")
        self.settings.set("sidebar-group-single-devices", True)  # a group of one, by choice
        self.assertIn("group-gpu", win.containers)
        self.assertEqual(sidebar.group_of(), {"gpu-demo-amd": "group-gpu"})
        self.settings.set("sidebar-group-single-devices", False)
        self.assertNotIn("group-gpu", win.containers)

    def test_two_devices_group_whatever_the_setting(self):
        win = self.make()
        self.settings.set("sidebar-group-single-devices", False)
        self.assertEqual(win.sidebar.group_of(), {"gpu-demo": "group-gpu",
                                                  "gpu-demo-amd": "group-gpu"})


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class BluetoothDevicesInTheSidebarTest(unittest.TestCase):
    """The demo's Bluetooth devices, each an entry beneath its adapter."""

    @classmethod
    def setUpClass(cls):
        Adw.init()
        cls.app = Adw.Application(flags=Gio.ApplicationFlags.NON_UNIQUE)
        cls.app.register(None)

    def make(self, lightweight=False):
        from helpers import make_context
        from proccoli.ui.window import MainWindow
        self.settings = Settings.for_tests()
        self.settings.set("lightweight", lightweight)
        ctx = make_context(self, demo=True, demo_computer=True, settings=self.settings)
        ctx.start()
        ctx.ticker.tick_now()
        win = MainWindow(self.app, ctx)
        self.addCleanup(win.destroy)
        return win

    def devices(self, win):
        return [i for i in win.sidebar.order() if i.startswith("bluetooth-hci0-device-")]

    def test_four_devices_beneath_the_adapter(self):
        win = self.make()
        sidebar = win.sidebar
        devices = self.devices(win)
        self.assertEqual([win.page(d).title for d in devices],
                         ["Demo Headphones", "Demo Keyboard", "Demo Mouse", "Demo Phone"])
        order = sidebar.order()
        self.assertEqual(order[order.index("bluetooth-hci0") + 1:][:4], devices)
        self.assertTrue(all(sidebar.group_of()[d] == "bluetooth-hci0" for d in devices))
        self.assertTrue(sidebar.items[devices[0]].nested)
        self.assertTrue(sidebar.items["bluetooth-hci0"].expander.get_visible())
        phone = win.page(devices[3]).sidebar_summary()
        self.assertEqual((phone.usage, phone.text()), (None, "Connected · Phone"))
        mouse = win.page(devices[2]).sidebar_summary()
        self.assertEqual(mouse.text(), "45 % · Mouse")
        headphones = win.page(devices[0])
        self.assertEqual(headphones.sidebar_summary().text(), "80 % · AAC · Playing")
        self.assertEqual(headphones.state_row.get_value(), "Playing")

    def test_collapsing_the_adapter_hides_its_devices(self):
        win = self.make()
        [first, *_] = self.devices(win)
        win.sidebar.toggle_group("bluetooth-hci0")
        self.assertFalse(win.sidebar.items[first].get_visible())
        self.assertIn("bluetooth-hci0", list(self.settings.get("sidebar-collapsed-groups")))

    def test_turned_off_one_entry_as_before(self):
        win = self.make()
        [first, *_] = self.devices(win)
        win.select_page(first)
        self.settings.set("sidebar-grouped-kinds", ["gpu", "drive", "network", "battery"])
        self.assertEqual(self.devices(win), [])
        self.assertEqual(win.visible_page_id(), "bluetooth-hci0")
        self.assertFalse(win.sidebar.items["bluetooth-hci0"].expander.get_visible())
        self.settings.set("sidebar-grouped-kinds", ["bluetooth"])
        self.assertEqual(len(self.devices(win)), 4)

    def test_lightweight_mode_builds_a_device_page_when_shown(self):
        from proccoli.ui.pages.bluetooth_device import BluetoothDevicePage
        win = self.make(lightweight=True)
        [first, *_] = self.devices(win)
        self.assertTrue(win.sidebar.items[first].nested)
        win.select_page(first)
        self.assertIsInstance(win.page(first), BluetoothDevicePage)


if __name__ == "__main__":
    unittest.main()

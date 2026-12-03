"""Bluetooth devices as sidebar entries beneath their adapter: which get
one, what each shows, and the entries following devices that connect and
disconnect. No display needed."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from helpers import FakeRoot, FakeSystem, bluez_tree  # noqa: E402

from proccoli.core.settings import Settings  # noqa: E402
from proccoli.devices.bluetooth import (  # noqa: E402
    BluetoothDevice, BluetoothDiscoverer, BluetoothMonitor, DeviceKeys)
from proccoli.ui import sidebar_groups  # noqa: E402
from proccoli.ui.bluetooth_devices import (  # noqa: E402
    AdapterDevices, DeviceEntries, connected, device_page_id, device_summary, summary_of)
from proccoli.ui.page import PageKind  # noqa: E402

HEADPHONES = {"address": "AA:BB:CC:00:00:01", "name": "Studio Headphones",
              "icon": "audio-headphones", "battery": 80, "codec": 2}
MOUSE = {"address": "AA:BB:CC:00:00:02", "name": "Travel Mouse", "icon": "input-mouse",
         "battery": 45}
PHONE = {"address": "AA:BB:CC:00:00:03", "name": "Phone", "icon": "phone"}


def adapter(test, devices=()):
    """A FakeSystem with ``devices`` on hci0, and hci0's monitor."""
    system = FakeSystem()
    system.bluez = bluez_tree(devices=devices)
    root = FakeRoot(test, {})
    keys = DeviceKeys(lambda: b"k" * 32)
    found = BluetoothDiscoverer(system, keys).discover(root.sysroot, Settings.for_tests())
    return system, BluetoothMonitor(found[0], system, root.sysroot, keys=keys)


class WhichDevicesTest(unittest.TestCase):
    def test_connected_devices_with_a_key(self):
        _system, monitor = adapter(self, [HEADPHONES, PHONE])
        monitor.refresh(1.0)
        devices = connected(monitor.latest)
        self.assertEqual(sorted(d.name for d in devices.values()), ["Phone", "Studio Headphones"])
        for key in devices:
            self.assertEqual(len(key), 12)
            self.assertNotIn("aabbcc", key)                     # a hash, not the address

    def test_a_device_without_an_address_gets_no_entry(self):
        snap = type("Snap", (), {"devices": [BluetoothDevice("Nameless")]})()
        self.assertEqual(connected(snap), {})
        self.assertEqual(connected(None), {})

    def test_the_page_id_is_the_adapters_and_the_key(self):
        self.assertEqual(device_page_id("bluetooth-hci0", "0123456789ab"),
                         "bluetooth-hci0-device-0123456789ab")


class SummaryTest(unittest.TestCase):
    def test_a_battery_is_the_meter_and_the_chart(self):
        device = BluetoothDevice("Studio Headphones", "Headphones", battery=80, codec="AAC",
                                 key="k")
        summary = device_summary(device, "line")
        self.assertEqual((summary.usage, summary.usage_text, summary.detail, summary.series),
                         (80, "80 %", "AAC", ["line"]))

    def test_playing_follows_the_battery(self):
        device = BluetoothDevice("Studio Headphones", "Headphones", battery=80, codec="AAC",
                                 key="k", playing=True)
        self.assertEqual(device_summary(device, None).text(), "80 % · AAC · Playing")

    def test_no_battery_its_state_and_kind(self):
        summary = device_summary(BluetoothDevice("Phone", "Phone", key="k"), None)
        self.assertEqual((summary.usage, summary.text(), summary.series),
                         (None, "Connected · Phone", []))
        speaker = BluetoothDevice("Speaker", "Speaker", codec="SBC", key="k", playing=True)
        self.assertEqual(device_summary(speaker, None).text(), "Playing · SBC")

    def test_playing_from_the_audio_link(self):
        system, monitor = adapter(self, [{**HEADPHONES, "playing": True}])
        monitor.refresh(1.0)
        [device] = monitor.latest.devices
        self.assertTrue(device.playing)
        system.bluez = bluez_tree(devices=[HEADPHONES])           # paused: idle
        monitor.refresh(2.0)
        self.assertFalse(monitor.latest.devices[0].playing)

    def test_from_the_adapters_monitor(self):
        _system, monitor = adapter(self, [MOUSE])
        monitor.refresh(1.0)
        monitor.refresh(2.0)
        [key] = connected(monitor.latest)
        summary = summary_of(monitor, key)
        self.assertEqual(summary.text(), "45 % · Mouse")
        self.assertEqual(summary.series[0].values[-1], 45)       # its battery line


class EntriesTest(unittest.TestCase):
    def test_entries_follow_devices_connecting_and_leaving(self):
        system, monitor = adapter(self, [HEADPHONES])
        monitor.refresh(1.0)
        added, removed = [], []
        entries = DeviceEntries(monitor, lambda d: added.append(d.name), removed.append)
        self.assertEqual(added, ["Studio Headphones"])           # already connected
        system.bluez = bluez_tree(devices=[HEADPHONES, MOUSE])
        monitor.refresh(2.0)
        self.assertEqual(added, ["Studio Headphones", "Travel Mouse"])
        monitor.refresh(3.0)
        self.assertEqual(len(added), 2)                          # nothing new: nothing added
        headphones = entries.shown[next(k for k, d in connected(monitor.latest).items()
                                        if d.name == "Studio Headphones")]
        system.bluez = bluez_tree(devices=[MOUSE])
        monitor.refresh(4.0)
        self.assertEqual(removed, [headphones])
        entries.close()
        self.assertEqual(len(removed), 2)                        # the mouse too
        system.bluez = bluez_tree(devices=[HEADPHONES])
        monitor.refresh(5.0)
        self.assertEqual(len(added), 2)                          # no longer following

    def test_detach_leaves_the_entries(self):
        _system, monitor = adapter(self, [HEADPHONES])
        monitor.refresh(1.0)
        removed = []
        DeviceEntries(monitor, lambda d: None, removed.append).detach()
        self.assertEqual(removed, [])


class AdapterDevicesTest(unittest.TestCase):
    def make(self, devices=(HEADPHONES, MOUSE), on=True, showing=None):
        self.system, self.monitor = adapter(self, list(devices))
        self.monitor.refresh(1.0)
        self.pages, self.selected, self.on = [], [], on
        self.showing = showing
        return AdapterDevices(lambda m, d: device_page_id(m.info.id, d.key),
                              self.pages.append, self.pages.remove, lambda: self.on,
                              lambda: self.showing, self.selected.append)

    def test_a_page_per_device(self):
        devices = self.make()
        devices.follow(self.monitor)
        self.assertEqual(len(self.pages), 2)
        self.assertTrue(all(p.startswith("bluetooth-hci0-device-") for p in self.pages))

    def test_turned_off_and_on(self):
        devices = self.make()
        devices.follow(self.monitor)
        self.on = False
        devices.sync()
        self.assertEqual(self.pages, [])
        self.on = True
        devices.sync()
        self.assertEqual(len(self.pages), 2)

    def test_off_from_the_start(self):
        devices = self.make(on=False)
        devices.follow(self.monitor)
        self.assertEqual(self.pages, [])

    def test_a_device_on_screen_that_leaves_goes_back_to_its_adapter(self):
        devices = self.make(devices=[HEADPHONES])
        devices.follow(self.monitor)
        self.showing = self.pages[0]
        self.system.bluez = bluez_tree()
        self.monitor.refresh(2.0)
        self.assertEqual(self.selected, ["bluetooth-hci0"])
        self.assertEqual(self.pages, [])

    def test_a_device_off_screen_leaves_quietly(self):
        devices = self.make(devices=[HEADPHONES], showing="cpu")
        devices.follow(self.monitor)
        self.system.bluez = bluez_tree()
        self.monitor.refresh(2.0)
        self.assertEqual(self.selected, [])

    def test_an_adapter_unplugged_takes_its_devices(self):
        devices = self.make()
        devices.follow(self.monitor)
        devices.forget("bluetooth-hci0")
        self.assertEqual(self.pages, [])
        devices.sync()
        self.assertEqual(self.pages, [])                         # not followed any more

    def test_a_new_monitor_for_the_adapter_replaces_the_old(self):
        devices = self.make()
        devices.follow(self.monitor)
        devices.follow(self.monitor)                             # Try Again
        self.assertEqual(len(self.pages), 2)


class ChoicesTest(unittest.TestCase):
    def test_bluetooth_is_turned_off_with_the_groups_in_sidebar_order(self):
        self.assertEqual(sidebar_groups.choices(),
                         [("gpu", "GPUs"), ("drive", "Drives"), ("network", "Network"),
                          ("bluetooth", "Bluetooth"), ("battery", "Batteries")])

    def test_nests(self):
        self.assertTrue(sidebar_groups.nests(PageKind.BLUETOOTH))
        self.assertTrue(sidebar_groups.nests("bluetooth", ["bluetooth"]))
        self.assertFalse(sidebar_groups.nests("bluetooth", ["gpu"]))
        self.assertFalse(sidebar_groups.nests(PageKind.GPU))     # a group, not nested

    def test_on_by_default(self):
        self.assertIn("bluetooth", Settings.for_tests().get(sidebar_groups.GROUPED_SETTING))


if __name__ == "__main__":
    unittest.main()

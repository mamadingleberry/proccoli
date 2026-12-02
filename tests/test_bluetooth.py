"""The Bluetooth reader: adapters and connected devices from BlueZ's
object tree, read through a fake ``System``; no BlueZ or display needed."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from helpers import FakeRoot, FakeSystem, bluez_tree  # noqa: E402

from proccoli.core.settings import Settings  # noqa: E402
from proccoli.devices import from_protocol, snapshot_codec  # noqa: E402
from proccoli.devices.base import DeviceKind  # noqa: E402
from proccoli.devices.bluetooth import (  # noqa: E402
    BluetoothDiscoverer, BluetoothMonitor, codec_name, kind_of, read_adapters)
from proccoli.devices.battery import BatteryDiscoverer  # noqa: E402
from proccoli.protocol import messages  # noqa: E402

HEADPHONES = {"address": "AA:BB:CC:00:00:01", "name": "Studio Headphones",
              "icon": "audio-headphones", "battery": 80, "codec": 2}
MOUSE = {"address": "AA:BB:CC:00:00:02", "name": "Travel Mouse", "icon": "input-mouse"}
A2DP_SINK = "0000110b-0000-1000-8000-00805f9b34fb"


def monitor_for(system, root, adapter="hci0"):
    found = BluetoothDiscoverer(system).discover(root.sysroot, Settings.for_tests())
    info = next(i for i in found if i.id == f"bluetooth-{adapter}")
    return BluetoothMonitor(info, system, root.sysroot)


class DiscoveryTest(unittest.TestCase):
    def test_one_entry_per_adapter(self):
        system = FakeSystem()
        system.bluez = bluez_tree(adapters=(("hci0", True), ("hci1", False)))
        found = BluetoothDiscoverer(system).discover(FakeRoot(self, {}).sysroot,
                                                     Settings.for_tests())
        self.assertEqual([i.id for i in found], ["bluetooth-hci0", "bluetooth-hci1"])
        self.assertEqual({i.kind for i in found}, {DeviceKind.BLUETOOTH})
        self.assertEqual(found[0].name, "Bluetooth")

    def test_no_bluez_or_no_adapter_no_entry(self):
        system = FakeSystem()                          # BlueZ isn't running
        discoverer = BluetoothDiscoverer(system)
        root = FakeRoot(self, {}).sysroot
        self.assertEqual(discoverer.discover(root, Settings.for_tests()), [])
        system.bluez = bluez_tree(adapters=())         # running, no adapter
        self.assertEqual(discoverer.discover(root, Settings.for_tests()), [])

    def test_addresses_stay_out_of_the_description(self):
        system = FakeSystem()
        system.bluez = bluez_tree(devices=[HEADPHONES])
        info = BluetoothDiscoverer(system).discover(FakeRoot(self, {}).sysroot,
                                                    Settings.for_tests())[0]
        described = json.dumps([info.name, info.description, dict(info.properties)])
        self.assertNotIn("00:00:00:00:00:01", described)


class ReadingTest(unittest.TestCase):
    def test_an_adapter_off(self):
        system = FakeSystem()
        system.bluez = bluez_tree(adapters=(("hci0", False),))
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        snap = monitor.latest
        self.assertFalse(snap.powered)
        self.assertEqual((snap.usage_text, snap.detail_text, snap.devices), ("Off", "", []))

    def test_on_with_nothing_connected(self):
        system = FakeSystem()
        system.bluez = bluez_tree(devices=[{**HEADPHONES, "connected": False}])
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        self.assertEqual((monitor.latest.usage_text, monitor.latest.detail_text),
                         ("On", "No devices connected"))

    def test_a_headset_connecting_and_leaving(self):
        system = FakeSystem()
        system.bluez = bluez_tree()
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        self.assertEqual(monitor.latest.devices, [])
        system.bluez = bluez_tree(devices=[HEADPHONES])
        monitor.refresh(2.0)
        [device] = monitor.latest.devices
        self.assertEqual((device.name, device.kind, device.icon, device.battery, device.codec),
                         ("Studio Headphones", "Headphones", "audio-headphones-symbolic",
                          80, "AAC"))
        self.assertEqual((monitor.latest.usage_text, monitor.latest.detail_text),
                         ("1 connected", "Studio Headphones · 80 %"))
        system.bluez = bluez_tree()
        monitor.refresh(3.0)
        self.assertEqual(monitor.latest.devices, [])

    def test_a_battery_change(self):
        system = FakeSystem()
        system.bluez = bluez_tree(devices=[HEADPHONES])
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        system.bluez = bluez_tree(devices=[{**HEADPHONES, "battery": 35}])
        monitor.refresh(2.0)
        self.assertEqual(monitor.latest.devices[0].battery, 35)

    def test_several_devices_sorted_with_the_lowest_battery(self):
        system = FakeSystem()
        system.bluez = bluez_tree(devices=[MOUSE, {**HEADPHONES, "battery": 20},
                                           {**MOUSE, "address": "AA:BB:CC:00:00:03",
                                            "name": "keyboard", "icon": "input-keyboard",
                                            "battery": 60}])
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        self.assertEqual([d.name for d in monitor.latest.devices],
                         ["keyboard", "Studio Headphones", "Travel Mouse"])
        self.assertEqual((monitor.latest.usage_text, monitor.latest.detail_text),
                         ("3 connected", "Lowest battery 20 %"))

    def test_each_device_under_its_own_adapter(self):
        tree = bluez_tree(adapters=(("hci0", True), ("hci1", True)),
                          devices=[HEADPHONES, {**MOUSE, "adapter": "hci1"}])
        adapters = read_adapters(tree)
        self.assertEqual([d.name for d in adapters["hci0"].devices], ["Studio Headphones"])
        self.assertEqual([d.name for d in adapters["hci1"].devices], ["Travel Mouse"])

    def test_bluez_not_answering_is_a_gap(self):
        system = FakeSystem()
        system.bluez = bluez_tree(devices=[HEADPHONES])
        monitor = monitor_for(system, FakeRoot(self, {}))
        system.bluez = None
        with self.assertLogs("proccoli.devices.base", "ERROR"):
            monitor.refresh(1.0)
        self.assertIsNone(monitor.latest)
        self.assertEqual(monitor.failures, 1)


class KindAndCodecTest(unittest.TestCase):
    def test_kinds_in_users_words(self):
        self.assertEqual(kind_of("input-gaming"), ("Game Controller", "input-gaming-symbolic"))
        self.assertEqual(kind_of("audio-card"), ("Speaker", "audio-speakers-symbolic"))
        self.assertEqual(kind_of(""), ("Device", "bluetooth-symbolic"))
        self.assertEqual(kind_of("something-new"), ("Device", "bluetooth-symbolic"))

    def test_codecs(self):
        def name(codec, uuid=A2DP_SINK, config=()):
            return codec_name({"Codec": codec, "UUID": uuid, "Configuration": list(config)})
        self.assertEqual(name(0), "SBC")
        self.assertEqual(name(2), "AAC")
        # Vendor codecs: the vendor and codec IDs, little-endian, first.
        self.assertEqual(name(0xFF, config=(0x2D, 0x01, 0, 0, 0xAA, 0, 0x3C)), "LDAC")
        self.assertEqual(name(0xFF, config=(0x4F, 0, 0, 0, 0x01, 0)), "aptX")
        self.assertEqual(name(0xFF, config=(1, 2)), "")
        self.assertEqual(name(6, uuid="00008f1-0000-1000-8000-00805f9b34fb"), "LC3")
        self.assertEqual(name(9), "")
        self.assertEqual(codec_name({}), "")

    def test_configuration_as_bytes_or_numbers(self):
        config = (0x4F, 0, 0, 0, 0x01, 0)
        for value in (bytes(config), list(config)):
            self.assertEqual(codec_name({"Codec": 0xFF, "UUID": A2DP_SINK,
                                         "Configuration": value}), "aptX")


class BatteriesTest(unittest.TestCase):
    """A classic Bluetooth mouse's battery is the kernel's, not BlueZ's: the
    page shows it, and the Batteries group doesn't show it twice."""

    MOUSE_SUPPLY = "/sys/class/power_supply/hid-aa:bb:cc:00:00:02-battery"

    def root(self):
        return FakeRoot(self, {f"{self.MOUSE_SUPPLY}/type": "Battery\n",
                               f"{self.MOUSE_SUPPLY}/scope": "Device\n",
                               f"{self.MOUSE_SUPPLY}/capacity": "65\n",
                               f"{self.MOUSE_SUPPLY}/present": "1\n"})

    def test_the_kernels_battery_when_bluez_has_none(self):
        root = self.root()
        adapters = read_adapters(bluez_tree(devices=[MOUSE]), root.sysroot)
        self.assertEqual(adapters["hci0"].devices[0].battery, 65)

    def test_bluez_battery_comes_first(self):
        root = self.root()
        adapters = read_adapters(bluez_tree(devices=[{**MOUSE, "battery": 90}]), root.sysroot)
        self.assertEqual(adapters["hci0"].devices[0].battery, 90)

    def test_not_shown_twice(self):
        found = BatteryDiscoverer().discover(self.root().sysroot, Settings.for_tests())
        self.assertEqual(found, [])


class ProtocolTest(unittest.TestCase):
    """A reading travels to the window as protocol 1.2, without addresses."""

    def snapshot(self):
        system = FakeSystem()
        system.bluez = bluez_tree(devices=[HEADPHONES, MOUSE])
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        return monitor.latest

    def test_the_window_rebuilds_the_same_snapshot(self):
        snap = self.snapshot()
        reading = json.loads(messages.dumps(messages.reading(snap)))
        self.assertEqual(reading["values"], {})
        back = from_protocol.snapshot("bluetooth", reading, 5.0)
        self.assertEqual((back.powered, back.devices, back.usage_text, back.detail_text),
                         (snap.powered, snap.devices, snap.usage_text, snap.detail_text))

    def test_no_address_crosses(self):
        text = messages.dumps(messages.reading(self.snapshot()))
        self.assertNotIn("AA:BB:CC", text.upper())
        self.assertNotIn("dev_", text)

    def test_the_snapshot_codec_round_trips(self):
        snap = self.snapshot()
        self.assertEqual(snapshot_codec.decode(snapshot_codec.encode(snap)), snap)

    def test_bad_records_are_dropped(self):
        reading = {"state": {"powered": True, "devices": ["x", {"name": "A", "battery": "?"}]}}
        back = from_protocol.snapshot("bluetooth", reading, 1.0)
        self.assertEqual([(d.name, d.battery, d.kind) for d in back.devices],
                         [("A", None, "Device")])
        self.assertEqual(messages.state_value([{"a": float("nan"), "b": [1]}, 3]),
                         [{"a": None, "b": None}])


class DemoTest(unittest.TestCase):
    def test_the_demo_has_headphones_and_a_mouse(self):
        from proccoli.devices.demo_machine import demo_system
        system = demo_system(FakeSystem)
        monitor = monitor_for(system, FakeRoot(self, {}))
        monitor.refresh(1.0)
        self.assertEqual([(d.name, d.codec) for d in monitor.latest.devices],
                         [("Demo Headphones", "AAC"), ("Demo Mouse", "")])


if __name__ == "__main__":
    unittest.main()

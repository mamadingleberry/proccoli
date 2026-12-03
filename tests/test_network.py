import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from helpers import FIXTURES, LAPTOP, FakeRoot  # noqa: E402

from proccoli.core import pciids  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402
from mamadingleberry_app.core.sysroot import SysRoot  # noqa: E402
from proccoli.devices.network import (  # noqa: E402
    NetType, NetworkDiscoverer, NetworkMonitor, net_type)

PCI = pciids.load(os.path.join(FIXTURES, "pci", "pci.ids"))


class PciIdsTest(unittest.TestCase):
    def test_lookup(self):
        self.assertEqual(PCI.vendor(0x8086), "Intel Corporation")
        self.assertEqual(PCI.device(0x8086, 0x46a3), "Alder Lake-P GT1 [UHD Graphics]")
        self.assertIsNone(PCI.device(0x8086, 0xffff))
        self.assertIsNone(PCI.vendor(None))
        self.assertNotIn(0x00, PCI.vendors)          # class section not parsed

    def test_missing_database_is_empty(self):
        self.assertEqual(pciids.load("/nonexistent/pci.ids").vendors, {})


class DiscoveryTest(unittest.TestCase):
    def test_laptop_interfaces(self):
        found = {i.id: i for i in NetworkDiscoverer(PCI).discover(
            SysRoot(LAPTOP), Settings.for_tests())}
        self.assertEqual(set(found), {"net-eno1", "net-wlp43s0"})   # lo skipped
        wifi, eth = found["net-wlp43s0"], found["net-eno1"]
        self.assertEqual((wifi.name, wifi.description), ("Wi-Fi Connection", "wlp43s0"))
        self.assertEqual(eth.name, "Ethernet Connection")
        self.assertEqual(wifi.properties["Manufacturer"], "Realtek Semiconductor Co., Ltd.")
        self.assertEqual(wifi.properties["Driver Used"], "rtw88_8821ce")
        self.assertEqual(eth.properties["Driver Used"], "e1000e")
        self.assertRegex(eth.properties["Hardware Address"], r"^02:00:00:00:00:")

    def test_virtual_interfaces_need_the_setting(self):
        root = FakeRoot(self, {"/sys/class/net/docker0/type": "1\n",
                               "/sys/class/net/wg0/type": "65534\n",
                               "/sys/class/net/wg0/uevent": "DEVTYPE=wireguard\n"},
                        dirs=["/sys/class/net/docker0/bridge"])
        settings = Settings.for_tests()
        self.assertEqual(NetworkDiscoverer(PCI).discover(root.sysroot, settings), [])
        settings.set("show-virtual-network-interfaces", True)
        found = {i.id: i for i in NetworkDiscoverer(PCI).discover(root.sysroot, settings)}
        self.assertEqual(found["net-docker0"].name, "Network Bridge")
        self.assertEqual(found["net-wg0"].name, "VPN")

    def test_types(self):
        root = SysRoot(LAPTOP)
        self.assertIs(net_type(root, "wlp43s0"), NetType.WIFI)
        self.assertIs(net_type(root, "eno1"), NetType.ETHERNET)


class MonitorTest(unittest.TestCase):
    def test_rates_and_connection_name(self):
        root = FakeRoot(self, {"/sys/class/net/wlan0/statistics/rx_bytes": "1000\n",
                               "/sys/class/net/wlan0/statistics/tx_bytes": "500\n",
                               "/sys/class/net/wlan0/speed": "-1\n"},
                        dirs=["/sys/class/net/wlan0/wireless"])
        [info] = NetworkDiscoverer(PCI).discover(
            root.sysroot, Settings.for_tests({"show-virtual-network-interfaces": True}))
        lookups = []
        m = NetworkMonitor(info, root.sysroot,
                           connection_name=lambda i: lookups.append(i) or "HomeNet")
        m.refresh(1.0)
        root.write("/sys/class/net/wlan0/statistics/rx_bytes", "5000\n")
        root.write("/sys/class/net/wlan0/statistics/tx_bytes", "1500\n")
        m.refresh(3.0)
        s = m.latest
        self.assertEqual((s.rx_bps, s.tx_bps), (2000.0, 500.0))
        self.assertEqual((s.total_rx, s.total_tx), (5000, 1500))
        self.assertIsNone(s.usage)
        self.assertIsNone(s.link_speed_mbps)     # -1 = link down / unknown
        self.assertEqual(s.network_name, "HomeNet")
        self.assertEqual(lookups, ["wlan0"])     # not looked up on every tick
        self.assertEqual(m.sort_order(), NetType.WIFI.order)


if __name__ == "__main__":
    unittest.main()


class LinkSpeedScaleTest(unittest.TestCase):
    """Network graphs topped at the link speed, so the same traffic always
    looks the same."""

    def test_the_link_speed_is_the_top(self):
        from mamadingleberry_app.core.axes import network_top
        self.assertEqual(network_top(1000, 5_000_000), 125_000_000)        # 1 Gb/s
        self.assertEqual(network_top(866.7, 0), 866.7e6 / 8)                # a Wi-Fi bitrate

    def test_without_a_speed_the_step_above_the_peak(self):
        from mamadingleberry_app.core.axes import network_top
        cases = ((0.0, 125_000), (100_000, 125_000), (200_000, 1_250_000),
                 (20_000_000, 125_000_000))
        for peak, top in cases:
            with self.subTest(peak=peak):
                self.assertEqual(network_top(None, peak), top)

    def test_traffic_above_a_stated_speed_still_fits(self):
        from mamadingleberry_app.core.axes import network_top
        self.assertEqual(network_top(10, 5_000_000), 12_500_000)          # 10 Mb/s said, 40 seen

    def test_beyond_the_last_step_the_peak_itself(self):
        from mamadingleberry_app.core.axes import network_top, NETWORK_STEPS
        self.assertEqual(network_top(None, NETWORK_STEPS[-1] * 2), NETWORK_STEPS[-1] * 2)


class WifiBitrateTest(unittest.TestCase):
    def wifi_root(self, speed="-1\n"):
        return FakeRoot(self, {"/sys/class/net/wlan0/statistics/rx_bytes": "1000\n",
                               "/sys/class/net/wlan0/statistics/tx_bytes": "500\n",
                               "/sys/class/net/wlan0/speed": speed},
                        dirs=["/sys/class/net/wlan0/wireless"])

    def monitor(self, root, iface="wlan0", rate=866.7):
        from proccoli.devices.base import DeviceInfo, DeviceKind
        info = DeviceInfo(f"net-{iface}", DeviceKind.NETWORK, "Wi-Fi Connection", iface,
                          "network-wireless-symbolic")
        asked = []
        m = NetworkMonitor(info, root.sysroot, 10,
                           link_rate=lambda i: asked.append(i) or rate)
        return m, asked

    def test_a_wifi_interface_gets_its_bitrate(self):
        m, asked = self.monitor(self.wifi_root())
        m.sample(1.0)
        snap = m.sample(2.0)
        self.assertEqual(snap.link_speed_mbps, 866.7)
        self.assertEqual(asked, ["wlan0"])                          # with the name, not each time

    def test_a_wired_speed_wins(self):
        m, _ = self.monitor(self.wifi_root("1000\n"))
        m.sample(1.0)
        self.assertEqual(m.sample(2.0).link_speed_mbps, 1000)

    def test_networkmanager_bitrate_in_mbps(self):
        from proccoli.devices.nm import NetworkManagerClient
        client = NetworkManagerClient()
        client._call = lambda *a: ("/org/freedesktop/NetworkManager/Devices/3",)
        client._property = lambda path, iface, name: 866700 if name == "Bitrate" else None
        self.assertEqual(client.wifi_bitrate_mbps("wlan0"), 866.7)
        client._property = lambda *a: 0                              # not connected
        self.assertIsNone(client.wifi_bitrate_mbps("wlan0"))
        client._call = lambda *a: None                               # no such device
        self.assertIsNone(client.wifi_bitrate_mbps("wlan0"))

    def test_the_sidebar_summary_is_topped_at_the_link(self):
        from proccoli.ui.summaries import summary_for
        m, _ = self.monitor(self.wifi_root())
        m.refresh(1.0)
        m.refresh(2.0)
        summary = summary_for(m, Settings.for_tests())
        self.assertEqual(summary.max_value, 866.7e6 / 8)
        self.assertEqual(summary.max_unit, "B/s")

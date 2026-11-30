"""The made-up computer behind --demo: /proc and /sys from a clock, read
by the real readers, with users and apps of its own."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli.core.settings import Settings  # noqa: E402
from proccoli.devices.demo_machine import (APPS, CPUS, PROCESSES, DemoRoot,  # noqa: E402
                                           busy_integral, demo_system)


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


class DemoRootTest(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.root = DemoRoot(self.clock)

    def test_files_and_folders(self):
        self.assertIn("proc", self.root.listdir("/"))
        self.assertIn("4410", self.root.listdir("/proc"))
        self.assertTrue(self.root.is_dir("/sys/class/net/wlp2s0/wireless"))
        self.assertFalse(self.root.is_dir("/proc/stat"))
        self.assertTrue(self.root.exists("/proc/stat"))
        self.assertIsNone(self.root.read_text("/etc/passwd"))      # nothing else
        self.assertEqual(self.root.read_int("/sys/block/sda/removable"), 1)
        self.assertEqual(self.root.link_name("/sys/class/net/wlp2s0/device/driver"), "iwlwifi")

    def test_counters_only_grow_and_readings_move(self):
        def busy():
            return int(self.root.read_text("/proc/stat").split()[1])
        rx = "/sys/class/net/wlp2s0/statistics/rx_bytes"
        before, rx_before = busy(), self.root.read_int(rx)
        temps = set()
        for _ in range(20):
            self.clock.t += 1.0
            self.assertGreaterEqual(busy(), before)
            self.assertGreaterEqual(self.root.read_int(rx), rx_before)
            before, rx_before = busy(), self.root.read_int(rx)
            temps.add(self.root.read_int("/sys/class/hwmon/hwmon2/temp1_input"))
        self.assertGreater(len(temps), 5)

    def test_busy_never_runs_backwards(self):
        values = [busy_integral(t / 10, 0.3, 0.29, 7, 1) for t in range(500)]
        self.assertEqual(values, sorted(values))

    def test_every_reader_reads_it(self):
        from proccoli.context import demo_discoverers
        from proccoli.core import pciids
        system = demo_system()
        settings = Settings.for_tests()
        for discoverer in demo_discoverers(system, pciids.PciIds({}, {})):
            infos = discoverer.discover(self.root, settings)
            with self.subTest(kind=discoverer.kind):
                self.assertTrue(infos)
                for info in infos:
                    monitor = discoverer.create_monitor(info, self.root, settings)
                    monitor.sample(0.0)
                    self.clock.t += 1.0
                    self.assertIsNotNone(monitor.sample(1.0))
        cpu = demo_discoverers(system, pciids.PciIds({}, {}))[0].discover(self.root, settings)
        self.assertEqual(cpu[0].properties["Logical Cores"], str(CPUS))


class DemoSystemTest(unittest.TestCase):
    def test_made_up_users_and_apps_and_no_actions(self):
        system = demo_system()
        self.assertEqual((system.user_name(0), system.user_name(1000)), ("root", "you"))
        self.assertEqual(system.desktop_app("firefox").name, APPS["firefox"][0])
        self.assertIsNone(system.desktop_app("org.example.Unknown"))
        for pid, *_ in PROCESSES:
            with self.assertRaises(PermissionError):
                system.kill(pid, 9)
            with self.assertRaises(PermissionError):
                system.set_affinity(pid, {0})


if __name__ == "__main__":
    unittest.main()

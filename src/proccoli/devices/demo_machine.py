"""A made-up computer for ``--demo``: its ``/proc`` and ``/sys``, computed
from a clock, so the real Processor, Memory, Drive, Network, Battery,
Bluetooth and process readers show every page with invented data and
never read the real system.

``DemoRoot`` is a ``SysRoot`` whose files live in memory: each is a string
or a function of the time (counters that grow, readings that drift). The
numbers move smoothly (sums of sine waves), so charts look like a machine
at work. ``DemoSystem`` is the ``System`` the demo uses: it names the
made-up users and apps, and it refuses every action on a process, since a
made-up PID may belong to a real one.
"""

from __future__ import annotations

import math
import time
from typing import Callable, Optional, Union

from .. import APP_ID, APP_NAME
from mamadingleberry_app.core.sysroot import SysRoot

CLK_TCK = 100
CPUS = 8
MEM_TOTAL_KB = 15_625_000              # 16.0 GB
SWAP_TOTAL_KB = 3_906_250              # 4.0 GB
BOOTED_S = 3 * 3600 + 17 * 60            # uptime when the demo starts
MAX_KHZ = 4_400_000

File = Union[str, Callable[[float], str]]

# (pid, name, user ID, app's cgroup unit, base processor %, memory MiB, I/O kB/s)
PROCESSES = [
    (1, "systemd", 0, "init.scope", 0.1, 14, 0),
    (812, "NetworkManager", 0, "NetworkManager.service", 0.2, 22, 0),
    (1904, "proccoli", 1000, f"app-gnome-{APP_ID}-1904.scope", 0.8, 74, 2),
    (2190, "gnome-shell", 1000, "session.slice/org.gnome.Shell@wayland.service", 6.0, 410, 4),
    (2301, "Xwayland", 1000, "session.slice/org.gnome.Shell@wayland.service", 0.6, 96, 0),
    (2410, "pipewire", 1000, "session.slice/pipewire.service", 0.9, 28, 0),
    (4410, "firefox", 1000, "app-gnome-firefox-4410.scope", 14.0, 1400, 220),
    (4433, "Isolated Web Co", 1000, "app-gnome-firefox-4410.scope", 7.0, 520, 30),
    (5120, "gnome-text-editor", 1000, "app-gnome-org.gnome.TextEditor-5120.scope",
     1.2, 160, 6),
    (5388, "nautilus", 1000, "app-gnome-org.gnome.Nautilus-5388.scope", 0.7, 190, 900),
    (6021, "gnome-terminal-", 1000, "app-gnome-org.gnome.Terminal-6021.scope", 0.5, 88, 0),
    (6044, "bash", 1000, "app-gnome-org.gnome.Terminal-6021.scope", 0.0, 6, 0),
    (9120, "ffmpeg", 1000, "app-gnome-org.gnome.Terminal-6021.scope", 22.0, 260, 5200),
]
COMMANDS = {4433: "/usr/lib/firefox/firefox -contentproc -isForBrowser",
            6021: "/usr/libexec/gnome-terminal-server",
            9120: "ffmpeg -i holiday.mkv -c:v libx264 holiday.mp4"}
USERS = {0: "root", 1000: "you"}
# The made-up apps: (name, icon name, description).
APPS = {
    "firefox": ("Firefox", "web-browser-symbolic", "Browse the web"),
    "org.gnome.TextEditor": ("Text Editor", "text-editor-symbolic", "Edit text files"),
    "org.gnome.Nautilus": ("Files", "folder-symbolic", "Access and organize files"),
    "org.gnome.Terminal": ("Terminal", "utilities-terminal-symbolic", "Use the command line"),
    APP_ID: (APP_NAME, APP_ID, "Monitor system resources"),
}


def wave(t: float, period: float, phase: float = 0.0) -> float:
    """0..1, smoothly."""
    return 0.5 + 0.5 * math.sin(2 * math.pi * t / period + phase)


def busy_integral(t: float, base: float, amp: float, period: float, phase: float) -> float:
    """Seconds busy up to ``t`` for a load of ``base + amp * sin(...)`` (a
    fraction of one CPU): its exact integral, so a counter read at any time
    agrees with every other reading."""
    w = 2 * math.pi / period
    return base * t + amp * (math.cos(phase) - math.cos(w * t + phase)) / w


class DemoRoot(SysRoot):
    """``/proc`` and ``/sys`` in memory, computed at ``clock()``."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        super().__init__("/nonexistent/proccoli-demo-machine")
        self.clock = clock
        self.start = clock()
        self.files: dict[str, File] = {}
        self.links: dict[str, str] = {}
        self.dirs: set[str] = {"/"}
        self._build()

    # -- SysRoot ------------------------------------------------------------------------

    def read_text(self, path) -> Optional[str]:
        f = self.files.get(str(path))
        if f is None:
            return None
        return f(self.clock() - self.start) if callable(f) else f

    def read_bytes(self, path, limit: int = 65536) -> Optional[bytes]:
        text = self.read_text(path)
        return None if text is None else text.encode()[:limit]

    def listdir(self, path) -> list[str]:
        p = str(path).rstrip("/") or "/"
        prefix = "/" if p == "/" else p + "/"
        names = {k[len(prefix):].split("/", 1)[0]
                 for k in (*self.files, *self.dirs, *self.links) if k.startswith(prefix)}
        names.discard("")
        return sorted(names)

    def exists(self, path) -> bool:
        p = str(path)
        return p in self.files or p in self.links or self.is_dir(p)

    def is_dir(self, path) -> bool:
        return (str(path).rstrip("/") or "/") in self.dirs

    def readlink(self, path) -> Optional[str]:
        return self.links.get(str(path))

    # -- building ------------------------------------------------------------------------

    def add(self, path: str, content: File) -> None:
        self.files[path] = content
        self._parents(path)

    def link(self, path: str, target: str) -> None:
        self.links[path] = target
        self._parents(path)

    def mkdir(self, path: str) -> None:
        self.dirs.add(path)
        self._parents(path)

    def _parents(self, path: str) -> None:
        parts = path.strip("/").split("/")[:-1]
        for i in range(len(parts)):
            self.dirs.add("/" + "/".join(parts[:i + 1]))

    def _build(self) -> None:
        self._cpu()
        self._memory()
        self._processes()
        self._drives()
        self._network()
        self._battery()

    # -- the processor -------------------------------------------------------------------

    def cpu_busy(self, cpu: int, t: float) -> float:
        """Seconds CPU ``cpu`` has been busy at ``t`` (since boot)."""
        base = 0.12 + 0.05 * (cpu % 3)
        return BOOTED_S * base + busy_integral(t, base + 0.15, 0.13 + 0.02 * cpu,
                                               18 + 3 * cpu, cpu)

    def _cpu(self) -> None:
        model = "Demo 8-Core Processor"
        self.add("/proc/cpuinfo", "\n".join(
            f"processor\t: {i}\nvendor_id\t: DemoVendor\nmodel name\t: {model}\n"
            f"physical id\t: 0\ncore id\t\t: {i // 2}\nflags\t\t: fpu sse2 svm\n"
            for i in range(CPUS)))

        def stat(t: float) -> str:
            lines, total_user = [], 0
            for i in range(CPUS):
                busy = self.cpu_busy(i, t)
                idle = BOOTED_S + t - busy
                user = int(busy * 0.8 * CLK_TCK)
                system = int(busy * 0.2 * CLK_TCK)
                lines.append(f"cpu{i} {user} 0 {system} {int(idle * CLK_TCK)} 0 0 0 0 0 0")
                total_user += 0
            rows = [list(map(int, line.split()[1:])) for line in lines]
            total = [sum(col) for col in zip(*rows)]
            return "\n".join([" ".join(["cpu "] + [str(v) for v in total])] + lines) + \
                f"\nbtime 1795400000\nprocesses 4120\nprocs_running 2\n"

        self.add("/proc/stat", stat)
        self.add("/proc/uptime", lambda t: f"{BOOTED_S + t:.2f} {(BOOTED_S + t) * 6:.2f}\n")
        for i in range(CPUS):
            base = f"/sys/devices/system/cpu/cpu{i}/cpufreq"
            self.add(f"{base}/cpuinfo_max_freq", f"{MAX_KHZ}\n")
            self.add(f"{base}/scaling_cur_freq",
                     lambda t, i=i: f"{int(1_400_000 + 2_600_000 * wave(t, 11 + i, i))}\n")
        hw = "/sys/class/hwmon/hwmon2"
        self.add(f"{hw}/name", "k10temp\n")
        self.add(f"{hw}/temp1_label", "Tctl\n")
        self.add(f"{hw}/temp1_input", lambda t: f"{int(46000 + 18000 * wave(t, 23))}\n")

    # -- memory --------------------------------------------------------------------------

    def _memory(self) -> None:
        def meminfo(t: float) -> str:
            used = int(MEM_TOTAL_KB * (0.38 + 0.12 * wave(t, 40)))
            available = MEM_TOTAL_KB - used
            swap_free = SWAP_TOTAL_KB - int(SWAP_TOTAL_KB * 0.08)
            return (f"MemTotal:       {MEM_TOTAL_KB} kB\nMemFree:        {available // 3} kB\n"
                    f"MemAvailable:   {available} kB\nBuffers:        204800 kB\n"
                    f"Cached:         {available // 2} kB\nSwapTotal:      {SWAP_TOTAL_KB} kB\n"
                    f"SwapFree:       {swap_free} kB\n")

        self.add("/proc/meminfo", meminfo)

    # -- processes -----------------------------------------------------------------------

    def _processes(self) -> None:
        for n, (pid, name, uid, unit, cpu, mib, io_kbs) in enumerate(PROCESSES):
            base = f"/proc/{pid}"
            start = 1000 + pid                     # clock ticks after boot

            def stat(t, pid=pid, name=name, cpu=cpu, n=n, start=start):
                used = busy_integral(t, cpu / 25, cpu / 25 * 0.6, 9 + n, n) if cpu else 0
                ticks = int((used + cpu / 100 * BOOTED_S / 4) * CLK_TCK)
                fields = [str(pid), f"({name})", "S", "1"] + ["0"] * 9 + \
                    [str(ticks * 4 // 5), str(ticks // 5)] + ["0", "0", "20", "0", "1", "0",
                                                              str(start)]
                return " ".join(fields) + " 0 0\n"

            def status(t, uid=uid, mib=mib, n=n):
                rss = int(mib * 1024 * (0.9 + 0.2 * wave(t, 30 + n, n)))
                return (f"Uid:\t{uid}\t{uid}\t{uid}\t{uid}\nVmRSS:\t{rss} kB\n"
                        f"VmSwap:\t{mib * 10} kB\n")

            def io(t, io_kbs=io_kbs, n=n):
                done = int(1024 * (io_kbs * t + io_kbs * 0.5 * 7 * wave(t, 7 + n, n)))
                return f"read_bytes: {done * 3 // 4}\nwrite_bytes: {done // 4}\n"

            self.add(f"{base}/stat", stat)
            self.add(f"{base}/status", status)
            self.add(f"{base}/io", io)
            self.add(f"{base}/cmdline", COMMANDS.get(pid, name).replace(" ", "\0") + "\0")
            self.add(f"{base}/cgroup", f"0::/user.slice/user-{uid}.slice/{unit}\n"
                     if uid else f"0::/system.slice/{unit}\n")

    # -- drives, network, battery -------------------------------------------------------------

    def _drives(self) -> None:
        for block, model, size_gb, rate in (("nvme0n1", "Demo NVMe SSD", 1000, 1.0),
                                            ("sda", "Demo USB Drive", 64, 0.15)):
            base = f"/sys/block/{block}"
            self.add(f"{base}/size", f"{size_gb * 1_000_000_000 // 512}\n")
            self.add(f"{base}/device/model", f"{model}\n")
            self.add(f"{base}/ro", "0\n")
            self.add(f"{base}/removable", "1\n" if block == "sda" else "0\n")
            self.add(f"{base}/queue/rotational", "0\n")
            if block == "sda":
                self.link(base, "../devices/pci0000:00/0000:00:14.0/usb2/2-1/block/sda")

            def stat(t, rate=rate):
                reads = int(2048 * rate * (t * 300 + 900 * wave(t, 17)))
                writes = int(2048 * rate * (t * 120 + 600 * wave(t, 29, 1)))
                busy_ms = int(1000 * rate * (t * 0.12 + 1.5 * wave(t, 13)))
                return (f"{reads // 8} 0 {reads} {busy_ms // 2} {writes // 8} 0 {writes} "
                        f"{busy_ms // 2} 0 {busy_ms} {busy_ms}\n")

            self.add(f"{base}/stat", stat)

    def _network(self) -> None:
        for iface, wifi, rx_rate in (("wlp2s0", True, 1_200_000), ("enp3s0", False, 90_000)):
            base = f"/sys/class/net/{iface}"
            self.mkdir(base)
            self.add(f"{base}/type", "1\n")
            self.add(f"{base}/address", "02:00:00:00:00:0" + ("1" if wifi else "2") + "\n")
            self.add(f"{base}/uevent", f"DEVTYPE={'wlan' if wifi else ''}\nINTERFACE={iface}\n")
            self.add(f"{base}/device/vendor", "0x8086\n" if wifi else "0x10ec\n")
            self.link(f"{base}/device/driver", "../../../bus/pci/drivers/" +
                      ("iwlwifi" if wifi else "r8169"))
            self.add(f"{base}/speed", "1000\n" if not wifi else "-1\n")
            if wifi:
                self.mkdir(f"{base}/wireless")
            self.add(f"{base}/statistics/rx_bytes",
                     lambda t, r=rx_rate: f"{int(r * t + r * 6 * wave(t, 21))}\n")
            self.add(f"{base}/statistics/tx_bytes",
                     lambda t, r=rx_rate: f"{int(r * 0.08 * t + r * 0.5 * wave(t, 9, 2))}\n")

    def _battery(self) -> None:
        base = "/sys/class/power_supply/BAT0"
        self.add(f"{base}/type", "Battery\n")
        self.add(f"{base}/scope", "System\n")
        self.add(f"{base}/status", "Discharging\n")
        self.add(f"{base}/manufacturer", "Demo\n")
        self.add(f"{base}/model_name", "Demo Battery\n")
        self.add(f"{base}/technology", "Li-ion\n")
        self.add(f"{base}/energy_full_design", "57000000\n")
        self.add(f"{base}/energy_full", "52000000\n")
        self.add(f"{base}/energy_now", lambda t: f"{int(52000000 * (0.72 - t / 36000))}\n")
        self.add(f"{base}/power_now", lambda t: f"{int(9_000_000 + 3_000_000 * wave(t, 25))}\n")
        self.add(f"{base}/capacity", lambda t: f"{int(72 - t / 360)}\n")
        self.add(f"{base}/voltage_now", "11800000\n")
        self.add(f"{base}/cycle_count", "212\n")


def demo_system(base_class=None):
    """The demo's ``System``: the real one for everything harmless, with
    made-up users and apps, and no action on any process (a made-up PID may
    be a real process's)."""
    from ..core.system import AppInfo, System

    class DemoSystem(base_class or System):
        def user_name(self, uid: Optional[int]) -> str:
            return USERS.get(uid, "") if uid is not None else ""

        def clk_tck(self) -> int:
            return CLK_TCK

        def desktop_app(self, app_id: str) -> Optional[AppInfo]:
            app = APPS.get(app_id)
            if app is None:
                return None
            from gi.repository import Gio
            name, icon, description = app
            return AppInfo(name, Gio.ThemedIcon.new(icon), description)

        def kill(self, pid: int, sig: int) -> None:
            raise PermissionError("not in demo mode")

        def bluetooth_available(self) -> bool:
            return True

        def bluez_objects(self) -> dict:
            return demo_bluez()

        def hci_dev_info(self, index: int) -> Optional[bytes]:
            return demo_hci_dev_info(time.monotonic()) if index == 0 else None

        def get_priority(self, pid: int) -> int:
            return 0

        def set_priority(self, pid: int, nice: int) -> None:
            raise PermissionError("not in demo mode")

        def get_affinity(self, pid: int) -> set[int]:
            return set(range(CPUS))

        def set_affinity(self, pid: int, cpus: set[int]) -> None:
            raise PermissionError("not in demo mode")

    return DemoSystem()


def demo_bluez() -> dict:
    """The made-up computer's Bluetooth, as BlueZ would describe it: an
    adapter that's on, with headphones playing over AAC, a mouse, a
    keyboard, and a phone that gives no battery."""
    adapter = "/org/bluez/hci0"
    headphones = f"{adapter}/dev_00_00_00_00_00_0A"
    mouse = f"{adapter}/dev_00_00_00_00_00_0B"
    keyboard = f"{adapter}/dev_00_00_00_00_00_0C"
    phone = f"{adapter}/dev_00_00_00_00_00_0D"

    def device(name: str, icon: str, path: str) -> dict:
        address = path.removeprefix(f"{adapter}/dev_").replace("_", ":")   # made up
        return {"Name": name, "Alias": name, "Icon": icon, "Connected": True,
                "Paired": True, "Adapter": adapter, "Address": address}

    return {
        adapter: {"org.bluez.Adapter1": {"Alias": "demo", "Powered": True,
                                         "Discoverable": False}},
        headphones: {"org.bluez.Device1": device("Demo Headphones", "audio-headphones", headphones),
                     "org.bluez.Battery1": {"Percentage": 80}},
        f"{headphones}/fd0": {"org.bluez.MediaTransport1": {
            "Device": headphones, "Codec": 2, "State": "active",
            "UUID": "0000110b-0000-1000-8000-00805f9b34fb"}},
        mouse: {"org.bluez.Device1": device("Demo Mouse", "input-mouse", mouse),
                "org.bluez.Battery1": {"Percentage": 45}},
        keyboard: {"org.bluez.Device1": device("Demo Keyboard", "input-keyboard", keyboard),
                   "org.bluez.Battery1": {"Percentage": 92}},
        phone: {"org.bluez.Device1": device("Demo Phone", "phone", phone)},
    }


def demo_hci_dev_info(t: float) -> bytes:
    """The demo adapter's ``struct hci_dev_info`` at ``t``: music going to
    the headphones (about 40 kB/s sent), a little coming back."""
    from .bluetooth import HCI_DEV_INFO
    sent = 40_000 * t + 8_000 * busy_integral(t, 0, 1, 30, 0)
    received = 1_500 * t + 1_000 * busy_integral(t, 0, 1, 20, 1)
    return HCI_DEV_INFO.pack(0, b"hci0", bytes(6), 1, 1, bytes(8), 0, 0, 0, 0, 0, 0, 0,
                             0, 0, 0, 0, 0, 0, 0, 0,
                             int(received) % 2 ** 32, int(sent) % 2 ** 32)

"""Bluetooth adapters and their connected devices, from BlueZ.

``System.bluez_objects()`` gives BlueZ's whole object tree in one call;
``read_adapters`` turns it into what the page shows: each adapter's state
and its connected devices with their kind, battery and audio codec. The
monitor asks once a tick, like every other device. Each adapter's
traffic comes from the kernel's counters (``System.hci_dev_info``).

Device addresses never leave this module: a device is known outside it by
a short keyed hash (``DeviceKeys``), which names its battery's line in the
history; the key's secret is kept in the history, so the same device keeps
its line from one run to the next.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import struct
from dataclasses import dataclass, field
from typing import Callable, Mapping, Optional

from mamadingleberry_app.core.sysroot import SysRoot
from mamadingleberry_app.core.ticker import graph_points
from mamadingleberry_app.core.units import format_percent
from .base import DeviceInfo, DeviceKind, Monitor, Snapshot
from .manager import Discoverer

ADAPTER = "org.bluez.Adapter1"
DEVICE = "org.bluez.Device1"
BATTERY = "org.bluez.Battery1"
TRANSPORT = "org.bluez.MediaTransport1"
POWER_SUPPLY = "/sys/class/power_supply"

# BlueZ's ``Icon`` (freedesktop icon names) as users name the device, with
# the symbolic icon the page shows.
KINDS = {
    "audio-headphones": ("Headphones", "audio-headphones-symbolic"),
    "audio-headset": ("Headset", "audio-headset-symbolic"),
    "audio-card": ("Speaker", "audio-speakers-symbolic"),
    "input-mouse": ("Mouse", "input-mouse-symbolic"),
    "input-keyboard": ("Keyboard", "input-keyboard-symbolic"),
    "input-gaming": ("Game Controller", "input-gaming-symbolic"),
    "input-tablet": ("Drawing Tablet", "input-tablet-symbolic"),
    "phone": ("Phone", "phone-symbolic"),
    "computer": ("Computer", "computer-symbolic"),
    "printer": ("Printer", "printer-symbolic"),
    "camera-photo": ("Camera", "camera-photo-symbolic"),
    "camera-video": ("Camera", "camera-photo-symbolic"),
}
OTHER_KIND = ("Device", "bluetooth-symbolic")

# A2DP's codec numbers; vendor codecs (0xFF) are named by the vendor and
# codec IDs at the start of their configuration.
A2DP_CODECS = {0x00: "SBC", 0x01: "MP3", 0x02: "AAC", 0x04: "ATRAC"}
VENDOR_CODECS = {(0x004F, 0x0001): "aptX", (0x00D7, 0x0024): "aptX HD",
                 (0x012D, 0x00AA): "LDAC", (0x000A, 0x0002): "aptX Low Latency"}
A2DP_UUIDS = ("0000110a-", "0000110b-")
LC3 = 0x06                                   # LE Audio's codec number

# ``struct hci_dev_info``: the flags (bit 0: up) at byte 16, and the last
# two of its ten counters are the bytes received and sent, 32-bit, wrapping.
HCI_DEV_INFO = struct.Struct("<H8s6sIB8s3xIIIHHHH10I")
COUNTER_WRAP = 2 ** 32
BATTERY_PREFIX = "battery-"


@dataclass(frozen=True)
class HciCounters:
    up: bool
    rx: int                                   # bytes received
    tx: int                                   # bytes sent


def parse_hci_dev_info(buf: Optional[bytes]) -> Optional[HciCounters]:
    """An adapter's state and byte counters from ``struct hci_dev_info``."""
    if not buf or len(buf) < HCI_DEV_INFO.size:
        return None
    fields = HCI_DEV_INFO.unpack_from(buf)
    return HciCounters(bool(fields[3] & 1), fields[-2], fields[-1])


def rate(before: int, after: int, seconds: float) -> float:
    """Bytes per second between two readings of a wrapping counter."""
    return ((after - before) % COUNTER_WRAP) / seconds


class DeviceKeys:
    """A short key for each device address: the first 12 hex characters
    of HMAC-SHA-256 with a secret, so the address can't be read back.
    ``source()`` gives the secret kept in the history (None: none yet);
    without one, a secret for this run only."""

    def __init__(self, source: Optional[Callable[[], Optional[bytes]]] = None) -> None:
        self.source = source
        self._secret: Optional[bytes] = None

    def key(self, address: str) -> str:
        if self._secret is None:
            self._secret = (self.source() if self.source else None) or secrets.token_bytes(32)
        return hmac.new(self._secret, address.upper().encode(), hashlib.sha256).hexdigest()[:12]


@dataclass
class BluetoothDevice:
    """A connected device as the page shows it."""
    name: str
    kind: str = OTHER_KIND[0]
    icon: str = OTHER_KIND[1]
    battery: Optional[int] = None          # percent
    codec: str = ""                        # audio only, e.g. "AAC"
    key: str = ""                          # DeviceKeys' key, never the address
    playing: bool = False                  # its audio link is sending sound now

    @property
    def battery_name(self) -> str:
        """Its battery's reading in the history, or "" for none."""
        return f"{BATTERY_PREFIX}{self.key}" if self.key and self.battery is not None else ""


@dataclass
class AdapterState:
    powered: bool = False
    discoverable: bool = False
    devices: list[BluetoothDevice] = field(default_factory=list)


def kind_of(icon: str) -> tuple[str, str]:
    """A device's kind and symbolic icon from BlueZ's ``Icon``."""
    return KINDS.get(icon or "", OTHER_KIND)


def codec_name(transport: Mapping) -> str:
    """The codec an audio transport uses, in its common name ("" unknown)."""
    codec = transport.get("Codec")
    if not isinstance(codec, int):
        return ""
    uuid = str(transport.get("UUID") or "").lower()
    if not uuid.startswith(A2DP_UUIDS):
        return "LC3" if codec == LC3 else ""
    if codec != 0xFF:
        return A2DP_CODECS.get(codec, "")
    config = bytes(transport.get("Configuration") or b"")
    if len(config) < 6:
        return ""
    vendor = int.from_bytes(config[0:4], "little")
    number = int.from_bytes(config[4:6], "little")
    return VENDOR_CODECS.get((vendor, number), "")


def power_supply_battery(sysroot: SysRoot, address: str) -> Optional[int]:
    """A device's battery as the kernel reports it (a classic Bluetooth
    mouse or keyboard: ``hid-<address>-battery``), when BlueZ doesn't."""
    if not address:
        return None
    needle = address.lower()
    for name in sysroot.listdir(POWER_SUPPLY):
        if needle in name.lower():
            return sysroot.read_int(f"{POWER_SUPPLY}/{name}/capacity")
    return None


def read_adapters(objects: Mapping, sysroot: Optional[SysRoot] = None,
                  keys: Optional[DeviceKeys] = None) -> dict[str, AdapterState]:
    """Every adapter (by its name, e.g. "hci0") with its connected
    devices, sorted by name, from BlueZ's object tree; ``keys`` gives each
    device its key."""
    adapters: dict[str, AdapterState] = {}
    paths: dict[str, str] = {}
    for path, interfaces in objects.items():
        props = interfaces.get(ADAPTER)
        if props is not None:
            name = path.rsplit("/", 1)[-1]
            adapters[name] = AdapterState(bool(props.get("Powered")),
                                          bool(props.get("Discoverable")))
            paths[path] = name
    codecs, playing = {}, set()
    for interfaces in objects.values():
        transport = interfaces.get(TRANSPORT)
        if transport is None:
            continue
        device = str(transport.get("Device") or "")
        codec = codec_name(transport)
        if codec:
            codecs[device] = codec
        if transport.get("State") == "active":
            playing.add(device)
    for path, interfaces in objects.items():
        props = interfaces.get(DEVICE)
        if props is None or not props.get("Connected"):
            continue
        adapter = paths.get(str(props.get("Adapter") or path.rsplit("/", 1)[0]))
        if adapter is None:
            continue
        kind, icon = kind_of(str(props.get("Icon") or ""))
        address = str(props.get("Address") or "")
        battery = (interfaces.get(BATTERY) or {}).get("Percentage")
        if not isinstance(battery, int) and sysroot is not None:
            battery = power_supply_battery(sysroot, address)
        name = str(props.get("Alias") or props.get("Name") or kind)
        adapters[adapter].devices.append(BluetoothDevice(
            name, kind, icon, battery if isinstance(battery, int) else None,
            codecs.get(path, ""), keys.key(address) if keys and address else "",
            path in playing))
    for state in adapters.values():
        state.devices.sort(key=lambda d: d.name.casefold())
    return adapters


@dataclass
class BluetoothSnapshot(Snapshot):
    powered: bool = False
    discoverable: bool = False
    devices: list[BluetoothDevice] = field(default_factory=list)
    rx_bps: Optional[float] = None    # None: off, or the first reading
    tx_bps: Optional[float] = None

    def history_values(self):
        values = {"rx": self.rx_bps, "tx": self.tx_bps}
        values.update({d.battery_name: d.battery for d in self.devices if d.battery_name})
        return values

    def history_units(self) -> Mapping[str, str]:
        units = {"rx": "B/s", "tx": "B/s"}
        units.update({d.battery_name: "%" for d in self.devices if d.battery_name})
        return units

    def state_values(self):
        return {"powered": self.powered, "discoverable": self.discoverable,
                "devices": [{"name": d.name, "kind": d.kind, "icon": d.icon,
                             "battery": d.battery, "codec": d.codec, "key": d.key}
                            for d in self.devices]}

    def state_units(self) -> Mapping[str, str]:
        return {}


def summary_texts(powered: bool, devices: list[BluetoothDevice]) -> tuple[str, str]:
    """The sidebar's usage and detail lines: whether it's on or how many
    devices are connected, then the one device or the lowest battery."""
    if not powered:
        return "Off", ""
    if not devices:
        return "On", "No devices connected"
    usage = "1 connected" if len(devices) == 1 else f"{len(devices)} connected"
    if len(devices) == 1:
        d = devices[0]
        return usage, d.name if d.battery is None else f"{d.name} · {format_percent(d.battery)}"
    batteries = [d.battery for d in devices if d.battery is not None]
    return usage, f"Lowest battery {format_percent(min(batteries))}" if batteries else ""


class BluetoothDiscoverer(Discoverer):
    kind = DeviceKind.BLUETOOTH
    rescan = True                 # a USB adapter can be plugged in or out

    def __init__(self, system, keys: Optional[DeviceKeys] = None) -> None:
        self.system = system
        self.keys = keys or DeviceKeys()

    def discover(self, sysroot: SysRoot, settings) -> list[DeviceInfo]:
        if not self.system.bluetooth_available():
            return []
        objects = self.system.bluez_objects()
        found = []
        for name in sorted(read_adapters(objects or {})):
            found.append(DeviceInfo(f"bluetooth-{name}", DeviceKind.BLUETOOTH, "Bluetooth",
                                    name, "bluetooth-symbolic", {"Device": name}))
        return found

    def create_monitor(self, info, sysroot, settings) -> Monitor:
        return BluetoothMonitor(info, self.system, sysroot, graph_points(settings), self.keys)


class BluetoothMonitor(Monitor):
    def __init__(self, info: DeviceInfo, system, sysroot: SysRoot, history_points: int = 60,
                 keys: Optional[DeviceKeys] = None) -> None:
        super().__init__(info, history_points)
        self.system = system
        self.sysroot = sysroot
        self.keys = keys or DeviceKeys()
        self.name = info.id.removeprefix("bluetooth-")
        self.index = int(self.name.removeprefix("hci") or 0)
        self._prev: Optional[tuple[float, HciCounters]] = None
        self.battery_names: dict[str, str] = {}    # battery reading -> device name
        self.history.define("rx", "B/s")
        self.history.define("tx", "B/s")

    def sort_name(self) -> str:
        return self.name

    def described_properties(self) -> dict[str, str]:
        """With each battery line's device name, so the history and
        exports can say whose line it is."""
        return {**super().described_properties(), **self.battery_names}

    def _rates(self, now: float) -> tuple[Optional[float], Optional[float]]:
        counters = parse_hci_dev_info(self.system.hci_dev_info(self.index))
        prev, self._prev = self._prev, ((now, counters) if counters and counters.up else None)
        if prev is None or self._prev is None or now <= prev[0]:
            return None, None
        dt, before = now - prev[0], prev[1]
        return rate(before.rx, counters.rx, dt), rate(before.tx, counters.tx, dt)

    def sample(self, now: float) -> BluetoothSnapshot:
        objects = self.system.bluez_objects()
        if objects is None:
            raise OSError("BlueZ isn't answering")
        state = read_adapters(objects, self.sysroot, self.keys).get(self.name) or AdapterState()
        for d in state.devices:
            if d.battery_name:
                self.battery_names[d.battery_name] = d.name
        rx, tx = self._rates(now)
        usage_text, detail = summary_texts(state.powered, state.devices)
        return BluetoothSnapshot(time=now, usage_text=usage_text, detail_text=detail,
                                 powered=state.powered, discoverable=state.discoverable,
                                 devices=state.devices, rx_bps=rx, tx_bps=tx)

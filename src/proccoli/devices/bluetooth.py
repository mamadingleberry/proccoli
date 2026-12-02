"""Bluetooth adapters and their connected devices, from BlueZ.

``System.bluez_objects()`` gives BlueZ's whole object tree in one call;
``read_adapters`` turns it into what the page shows: each adapter's state
and its connected devices with their kind, battery and audio codec. The
monitor asks once a tick, like every other device. Device addresses are
used here to find a battery and never leave this module.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Optional

from ..core.sysroot import SysRoot
from ..core.units import format_percent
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


@dataclass
class BluetoothDevice:
    """A connected device as the page shows it."""
    name: str
    kind: str = OTHER_KIND[0]
    icon: str = OTHER_KIND[1]
    battery: Optional[int] = None          # percent
    codec: str = ""                        # audio only, e.g. "AAC"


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


def read_adapters(objects: Mapping, sysroot: Optional[SysRoot] = None
                  ) -> dict[str, AdapterState]:
    """Every adapter (by its name, e.g. "hci0") with its connected
    devices, sorted by name, from BlueZ's object tree."""
    adapters: dict[str, AdapterState] = {}
    paths: dict[str, str] = {}
    for path, interfaces in objects.items():
        props = interfaces.get(ADAPTER)
        if props is not None:
            name = path.rsplit("/", 1)[-1]
            adapters[name] = AdapterState(bool(props.get("Powered")),
                                          bool(props.get("Discoverable")))
            paths[path] = name
    codecs = {}
    for interfaces in objects.values():
        transport = interfaces.get(TRANSPORT)
        codec = codec_name(transport) if transport is not None else ""
        if codec:
            codecs[str(transport.get("Device") or "")] = codec
    for path, interfaces in objects.items():
        props = interfaces.get(DEVICE)
        if props is None or not props.get("Connected"):
            continue
        adapter = paths.get(str(props.get("Adapter") or path.rsplit("/", 1)[0]))
        if adapter is None:
            continue
        kind, icon = kind_of(str(props.get("Icon") or ""))
        battery = (interfaces.get(BATTERY) or {}).get("Percentage")
        if not isinstance(battery, int) and sysroot is not None:
            battery = power_supply_battery(sysroot, str(props.get("Address") or ""))
        name = str(props.get("Alias") or props.get("Name") or kind)
        adapters[adapter].devices.append(BluetoothDevice(
            name, kind, icon, battery if isinstance(battery, int) else None,
            codecs.get(path, "")))
    for state in adapters.values():
        state.devices.sort(key=lambda d: d.name.casefold())
    return adapters


@dataclass
class BluetoothSnapshot(Snapshot):
    powered: bool = False
    discoverable: bool = False
    devices: list[BluetoothDevice] = field(default_factory=list)

    def history_values(self):
        return {}                     # nothing graphed yet

    def history_units(self) -> Mapping[str, str]:
        return {}

    def state_values(self):
        return {"powered": self.powered, "discoverable": self.discoverable,
                "devices": [{"name": d.name, "kind": d.kind, "icon": d.icon,
                             "battery": d.battery, "codec": d.codec} for d in self.devices]}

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

    def __init__(self, system) -> None:
        self.system = system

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
        return BluetoothMonitor(info, self.system, sysroot)


class BluetoothMonitor(Monitor):
    def __init__(self, info: DeviceInfo, system, sysroot: SysRoot) -> None:
        super().__init__(info, 2)
        self.system = system
        self.sysroot = sysroot
        self.name = info.id.removeprefix("bluetooth-")

    def sort_name(self) -> str:
        return self.name

    def sample(self, now: float) -> BluetoothSnapshot:
        objects = self.system.bluez_objects()
        if objects is None:
            raise OSError("BlueZ isn't answering")
        state = read_adapters(objects, self.sysroot).get(self.name) or AdapterState()
        usage_text, detail = summary_texts(state.powered, state.devices)
        return BluetoothSnapshot(time=now, usage_text=usage_text, detail_text=detail,
                                 powered=state.powered, discoverable=state.discoverable,
                                 devices=state.devices)

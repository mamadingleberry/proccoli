"""The composition root: the one place that creates Proccoli's services and
wires them together (dependency injection by hand).

The application calls ``build_context()`` with defaults (the real system).
Tests call it with fakes (``Settings.for_tests()``, a fake ``System``, a
fixture ``SysRoot``), and get exactly the same object graph.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .core import pciids
from .core.logs import performance_log
from .core.privileged import PrivilegedHelper, helper_argv, helper_protocol, optional_helper
from .core.profile import Profile, profile_of
from mamadingleberry_app.core.sysroot import SysRoot
from .core.system import System
from mamadingleberry_app.core.ticker import Ticker
from .devices.base import DeviceKind
from .devices.manager import DeviceManager
from .devices.source import DeviceSource
from .processes.actions import ProcessActions
from .processes.model import read_start_time
from .processes.apps import AppGrouper, AppIconLookup
from .processes.monitor import ProcessMonitor

_DEFAULT = object()


@dataclass
class AppContext:
    settings: object
    ticker: Ticker
    system: System
    sysroot: SysRoot
    pci: pciids.PciIds
    devices: Optional[DeviceSource]         # None: no device pages (placeholders)
    processes: Optional[ProcessMonitor]     # None: no Apps/Processes pages
    actions: ProcessActions
    grouper: AppGrouper
    app_icons: AppIconLookup                # app icon by PID (GPU Processes tab)
    helper: Optional[PrivilegedHelper]
    demo: bool = False
    pages: object = None        # ui.pages.factory.PageFactory; the window makes one if None
    theme: object = None        # ui.theme.Theme; the window makes one if None
    perf_log: object = None     # mamadingleberry_app.core.applog.PerformanceLog
    profile: Profile = field(default_factory=Profile.full)   # lightweight mode

    def start(self) -> None:
        if self.devices is not None:
            self.devices.start(self.ticker)
        if self.processes is not None:
            self.processes.follow(self.ticker)

    def stop(self) -> None:
        self.ticker.stop()
        if self.perf_log is not None:
            self.perf_log.shutdown()
            self.perf_log = None
        if self.devices is not None:
            self.devices.stop()


def build_context(settings, *, demo: bool = False, system: Optional[System] = None,
                  sysroot: Optional[SysRoot] = None, pci: Optional[pciids.PciIds] = None,
                  ticker: Optional[Ticker] = None,
                  helper_command: object = _DEFAULT,
                  connection_name: object = _DEFAULT,
                  gpu_registry=None, remote: object = False,
                  machine: bool = False, demo_computer: bool = True) -> AppContext:
    """Wire up the app. Every argument defaults to the real system; pass
    fakes to test. The profile (full or lightweight) comes with
    ``settings`` (``core.profile.ProfileSettings``). ``helper_command=None`` disables privileged actions;
    ``connection_name=None`` skips NetworkManager; ``gpu_registry`` replaces
    the GPU backends (``gpu.registry.standard_registry()``).
    ``remote``: the window reads no devices; ``proccoli``
    does and sends every reading (``devices.remote.RemoteDeviceManager``):
    True for the session bus, or a ``Gio.DBusConnection`` (tests). Off
    for ``--demo`` (made-up devices) and by default (tests). ``machine``:
    follow the machine recorder, on the system bus. ``demo_computer``:
    with ``demo``, the made-up computer's processor, memory, drives,
    network, battery and processes too (off: only the demo GPUs and device,
    for tests about those)."""
    if demo and demo_computer:
        # A made-up computer: its own /proc and /sys, users and apps, and
        # no action ever reaches a real process.
        from .devices.demo_machine import DemoRoot, demo_system
        system = system or demo_system()
        sysroot = sysroot or DemoRoot()
        helper_command = None
    system = system or System()
    sysroot = sysroot or SysRoot("/")
    profile = profile_of(settings)
    if pci is None:
        # (A remote window names no devices: the collector does.)
        pci = pciids.on_demand() if profile.pci_on_demand or remote else pciids.load()
    ticker = ticker or Ticker()
    ticker.follow(settings)
    if helper_command is _DEFAULT:
        argv = helper_argv(trusted=system.trusted_executable)
        helper = optional_helper(system, argv, helper_protocol(argv))
    else:
        helper = optional_helper(system, helper_command)

    if remote and not demo:
        from .devices.remote import RemoteDeviceManager
        devices = RemoteDeviceManager(settings, None if remote is True else remote,
                                      system=system, helper=helper, machine=machine)
    else:
        devices = DeviceManager(sysroot, settings)
    if remote and not demo:
        processes = ProcessMonitor(sysroot, settings, system,
                                   gpu_controllers=lambda: devices.monitors(DeviceKind.GPU))
    elif demo:
        from .devices.demo import DemoDiscoverer, DemoGpuDiscoverer
        for discoverer in demo_discoverers(system, pci) if demo_computer else []:
            devices.register(discoverer)
        devices.register(DemoDiscoverer())
        devices.register(DemoGpuDiscoverer(system))
        # The made-up computer's processes (sysroot is its DemoRoot).
        processes = (ProcessMonitor(sysroot, settings, system,
                                    gpu_controllers=lambda: devices.monitors(DeviceKind.GPU))
                     if demo_computer else None)
    else:
        for discoverer in standard_discoverers(system, pci, connection_name, gpu_registry, helper):
            devices.register(discoverer)
        processes = ProcessMonitor(sysroot, settings, system,
                                   gpu_controllers=lambda: devices.monitors(DeviceKind.GPU))

    grouper = AppGrouper(system.desktop_app)
    # In demo mode, sysroot is the made-up computer: its PIDs are the
    # demo GPUs' clients too.
    icon_root = sysroot
    # Before anything else connects to the ticker, so it times whole ticks.
    perf_log = performance_log(sysroot, system.clk_tck(), ticker, settings)
    # Start times identify processes for the root helper.
    actions = ProcessActions(system, helper, lambda pid: read_start_time(sysroot, pid))
    return AppContext(settings=settings, ticker=ticker, system=system, sysroot=sysroot,
                      pci=pci, devices=devices, processes=processes,
                      actions=actions, grouper=grouper,
                      app_icons=(AppIconLookup(icon_root, grouper) if profile.app_icons
                                 else None),
                      helper=helper, demo=demo, perf_log=perf_log, profile=profile)


@dataclass
class MetricsContext:
    """What ``proccoli`` runs: the devices and the clock
    that drives them; no processes, icons, helper or UI."""
    settings: object
    ticker: Ticker
    system: System
    sysroot: SysRoot
    devices: DeviceManager
    profile: Profile
    # Bluetooth devices' keys; the recorder gives them the history's secret.
    device_keys: object = None

    def start(self) -> None:
        """Discover the devices and start ticking (the window starts its
        ticker when it shows; the collector has nothing else to wait for)."""
        self.devices.start(self.ticker)
        self.ticker.start()

    def stop(self) -> None:
        self.ticker.stop()
        self.devices.stop()


def build_metrics_context(settings, *, system: Optional[System] = None,
                          sysroot: Optional[SysRoot] = None,
                          pci: Optional[pciids.PciIds] = None,
                          ticker: Optional[Ticker] = None,
                          connection_name: object = _DEFAULT,
                          gpu_registry=None) -> MetricsContext:
    """The collector's composition root: the window's discoverers, without
    the privileged helper (GPU sources that need a password stay off),
    under ``Profile.metrics()``. ``settings`` should carry that profile
    (``profile_settings``)."""
    system = system or System()
    sysroot = sysroot or SysRoot("/")
    pci = pci or pciids.on_demand()
    ticker = ticker or Ticker()
    ticker.follow(settings)
    devices = DeviceManager(sysroot, settings)
    from .devices.bluetooth import DeviceKeys
    keys = DeviceKeys()
    for discoverer in standard_discoverers(system, pci, connection_name, gpu_registry, None,
                                           keys):
        devices.register(discoverer)
    return MetricsContext(settings=settings, ticker=ticker, system=system, sysroot=sysroot,
                          devices=devices, profile=profile_of(settings), device_keys=keys)


def demo_discoverers(system: System, pci: pciids.PciIds) -> list:
    """The real readers, for the made-up computer's processor, memory,
    drives, network, battery and Bluetooth (its GPUs are the demo's own)."""
    from .devices.battery import BatteryDiscoverer
    from .devices.bluetooth import BluetoothDiscoverer
    from .devices.cpu import CpuDiscoverer
    from .devices.drive import DriveDiscoverer
    from .devices.memory import MemoryDiscoverer
    from .devices.network import NetworkDiscoverer
    names = {"wlp2s0": "Home Wi-Fi", "enp3s0": "Wired Connection"}
    return [CpuDiscoverer(system.machine()), MemoryDiscoverer(), DriveDiscoverer(),
            NetworkDiscoverer(pci, names.get, None), BatteryDiscoverer(),
            BluetoothDiscoverer(system)]


def standard_discoverers(system: System, pci: pciids.PciIds,
                         connection_name: object = _DEFAULT, gpu_registry=None,
                         helper=None, device_keys=None) -> list:
    from .devices.battery import BatteryDiscoverer
    from .devices.bluetooth import BluetoothDiscoverer
    from .devices.cpu import CpuDiscoverer
    from .devices.drive import DriveDiscoverer
    from .devices.memory import MemoryDiscoverer
    from .devices.network import NetworkDiscoverer
    from .gpu.controller import GpuDiscoverer
    from .gpu.registry import standard_registry

    link_rate = None                 # a Wi-Fi interface's bitrate, from NetworkManager
    if connection_name is _DEFAULT:
        from .devices.nm import NetworkManagerClient
        client = NetworkManagerClient()
        connection_name, link_rate = client.connection_name, client.wifi_bitrate_mbps
    return [
        CpuDiscoverer(system.machine()),
        MemoryDiscoverer(),
        GpuDiscoverer(gpu_registry or standard_registry(), pci, system, helper),
        DriveDiscoverer(),
        NetworkDiscoverer(pci, connection_name, link_rate),
        BatteryDiscoverer(),
        BluetoothDiscoverer(system, device_keys),
    ]

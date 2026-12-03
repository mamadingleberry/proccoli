"""The window's devices, read by ``proccoli``: the window itself reads no device files.

``RemoteDeviceManager`` has the ``DeviceManager`` interface the window
uses (``monitors``, ``monitor(id)``, ``device-added``,
``device-removed``, ``retry``), filled from the collector's D-Bus service
(``metrics_service``). Its monitors (``remote_monitors``) have the
``Monitor`` interface (and a GPU's the ``GpuController`` one the GPU page
uses), so pages, the sidebar, the Overview and the history's graph
filling don't change: each readings
message (the documented protocol: ``Describe``, ``Listen``, ``Message``)
is turned back into snapshots (``from_protocol``) and fed to each
monitor's ``refresh``, which records it in its ``History`` and emits
``updated``, as a local monitor does after sampling. A recorder older
than the protocol is read in its old form (its readings decoded by
``snapshot_codec``).

Finding the recorder, following it and reading its messages is the
shared ``client.RecorderClient``'s work; this adds the window's own
calls (``Retry``, ``Flush``, ``AttachDetail``). Watching the recorder's
name asks the bus to start it if nobody owns it (D-Bus activation); while
it's away ``connected`` is False and ``status`` says why, for the
window's banner. All calls are asynchronous; the bus connection and the
clock are injected, so tests run it against a collector on a private bus.
"""

from __future__ import annotations

import logging
import os
import time
from typing import Callable, Optional

from gi.repository import Gio

from ..client import recorder
from ..client.recorder import RecorderClient
from ..client.transports import DBusTransport
from mamadingleberry_app.core.connections import Connections
from mamadingleberry_app.core.ticker import PLAN_KEYS, graph_plan
from ..gpu.controller import DetailState
from .base import FailedMonitor
from .remote_monitors import RemoteGpuController, RemoteMonitor, described_of, monitor_for
from .source import DeviceSource

log = logging.getLogger(__name__)


class RemoteDeviceManager(DeviceSource):
    """Receives the recorder's readings over D-Bus; this process reads no devices."""

    remote = True

    def __init__(self, settings, connection: Optional[Gio.DBusConnection] = None,
                 clock: Callable[[], float] = time.monotonic,
                 auto_start: bool = True, system=None, helper=None,
                 machine: bool = False) -> None:
        """``connection``: a bus to use (tests); None: the session bus, or
        the system bus with ``machine`` (the machine recorder's, which the
        bus never starts: ``auto_start`` is off for it).
        ``auto_start``: ask the bus to start the collector when it's away.
        ``system`` and ``helper`` (``core.privileged``): to start a GPU
        detail source that needs administrator rights for the collector."""
        super().__init__(settings)
        self.system = system
        self.helper = helper
        self.clock = clock
        self.machine = machine
        self.connected = False
        self.status = "Connecting to proccoli…"
        self.transport = DBusTransport(
            connection, bus=Gio.BusType.SYSTEM if machine else Gio.BusType.SESSION,
            auto_start=auto_start and not machine)
        self.client = RecorderClient(self.transport, on_devices=self._have_devices,
                                     on_message=self._on_message, on_status=self._on_status,
                                     on_old_readings=self._on_old_readings)
        self.connections = Connections()
        self.connections.watch(settings, PLAN_KEYS, lambda *_: self._on_plan_changed())

    # -- the interface the window uses ---------------------------------------------------

    def refresh(self, now: float) -> None:
        """The collector refreshes; readings arrive by themselves."""

    def rescan(self) -> None:
        """The collector rescans."""

    def retry(self, device_id: str) -> bool:
        """A failed device's *Try Again*: the collector rebuilds it (and
        says so with ``DeviceRemoved`` / ``DeviceAdded``)."""
        if not isinstance(self._monitors.get(device_id), FailedMonitor):
            return False
        return self.client.call("Retry", ("(s)", (device_id,)))

    def flush(self, then: Callable[[], None]) -> None:
        """Ask the collector to write out its buffered readings, and call
        ``then`` when it has (or at once, when it's away or doesn't know
        how), so the window's history refill includes the last seconds."""
        def done(_answer, failed) -> None:
            if failed is not None:               # an older collector: refill anyway
                log.debug("collector Flush: %s", failed.message)
            then()

        if not self.client.call("Flush", done=done):
            then()

    def start_elevated_detail(self, gpu: "RemoteGpuController") -> bool:
        """Start ``gpu``'s detail source through pkexec (the password is
        asked for here, where there's a window) and send its output to the
        collector, which reads and records it. False if it can't start."""
        cls = gpu.detail_class
        argv = cls.elevated_argv(gpu.gpu, self.settings, self.helper) if cls else None
        if argv is None or self.system is None or not self.connected:
            return False
        fd = self.system.spawn_reading(argv)
        if fd is None:
            return False

        def done(attached, failed) -> None:
            if failed is not None:
                log.info("%s: the collector didn't take the details: %s",
                         gpu.info.id, failed.message)
            if not attached:
                gpu._show_state(DetailState.FAILED,
                                "The recorder couldn't take the detailed statistics")

        try:
            self.transport.call_with_fd("AttachDetail", ("(sh)", (gpu.info.id, 0)), fd,
                                        done, reply="(b)")
        finally:
            os.close(fd)                     # the recorder has its own copy
        return True

    # -- lifecycle ---------------------------------------------------------------------

    def start(self, ticker=None) -> None:
        """Start watching for the collector (the ticker isn't needed: the
        collector's readings set the pace)."""
        self.started = True
        self.client.start()

    def stop(self) -> None:
        self.connections.disconnect_all()
        self.client.stop()
        for m in self._monitors.values():
            m.stop()

    def reconnect(self) -> None:
        """*Try Again*: watch afresh (and ask the bus to start it)."""
        self.client.reconnect()

    @property
    def auto_start(self) -> bool:
        """Whether watching asks the bus to start the recorder."""
        return self.transport.auto_start

    @auto_start.setter
    def auto_start(self, value: bool) -> None:
        self.transport.auto_start = value and not self.machine

    @property
    def old_form(self) -> bool:
        """Whether the recorder is older than the protocol."""
        return self.client.old_form

    # -- the collector comes and goes ------------------------------------------------------

    def _set_status(self, connected: bool, status: str) -> None:
        if (connected, status) != (self.connected, self.status):
            log.info("collector: %s", status)
        super()._set_status(connected, status)

    def _on_status(self, connected: bool, reason: str, detail: str) -> None:
        if reason == recorder.RECEIVING:
            text = "Receiving readings from proccoli"
        elif reason == recorder.GONE:
            text = ("Not receiving readings: the machine's recorder isn't running"
                    if self.machine else "Not receiving readings: proccoli isn't running")
        elif reason == recorder.UNREADABLE:
            text = "proccoli sent readings this window can't read: update Proccoli"
        elif reason == recorder.NO_BUS:
            text = f"No {'system' if self.machine else 'session'} bus: {detail}"
        else:
            text = f"proccoli didn't answer: {detail}"
        self._set_status(connected, text)

    def _have_devices(self, devices: list) -> None:
        """The recorder's devices: add the new, drop the gone."""
        seen = set()
        for data in map(described_of, devices):
            seen.add(data["id"])
            if data["id"] not in self._monitors:
                self._add(data)
        for device_id in [i for i in self._monitors if i not in seen]:
            self._remove(device_id)

    # -- devices and readings ----------------------------------------------------------------

    def _add(self, data: dict) -> None:
        monitor = monitor_for(data, self.settings, self.start_elevated_detail)
        monitor.set_history_plan(*graph_plan(self.settings))
        self._monitors[monitor.info.id] = monitor
        self.emit("device-added", monitor)

    def _remove(self, device_id: str) -> None:
        monitor = self._monitors.pop(device_id, None)
        if monitor is not None:
            monitor.stop()
            self.emit("device-removed", device_id)

    def _device_added(self, data: dict) -> None:
        if data["id"] in self._monitors:
            self._remove(data["id"])               # rebuilt (Retry)
        self._add(data)

    def _on_message(self, message: dict, _text: str) -> None:
        kind = message["type"]
        if kind == "readings":
            found = message.get("devices")
            now = self.clock()
            self.readings += 1
            for device_id, data in (found.items() if isinstance(found, dict) else ()):
                monitor = self._monitors.get(device_id)
                if isinstance(monitor, RemoteMonitor):
                    monitor.feed_message(data, now)
        elif kind == "device-added":
            self._device_added(described_of(message["device"]))
        elif kind == "device-removed":
            self._remove(message["id"])

    def _on_old_readings(self, _time_ms: int, payload: dict) -> None:
        """An old recorder's readings: each device's encoded snapshot."""
        now = self.clock()
        self.readings += 1
        for device_id, data in payload.items():
            monitor = self._monitors.get(device_id)
            if isinstance(monitor, RemoteMonitor):
                monitor.feed(data, now)

    def _on_plan_changed(self) -> None:
        plan = graph_plan(self.settings)
        for m in self._monitors.values():
            m.set_history_plan(*plan)

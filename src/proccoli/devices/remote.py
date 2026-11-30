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
than the protocol is read in its old form (``Devices``, ``Subscribe``,
``Readings``, decoded by ``snapshot_codec``).

Watching the collector's name asks the bus to start it if nobody owns it
(D-Bus activation, ``AUTO_START``); while it's away ``connected`` is False
and ``status`` says why, for the window's banner. All calls are
asynchronous; the bus connection and the clock are injected, so tests run
it against a collector on a private bus.
"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Callable, Optional

from gi.repository import Gio, GLib

from ..core.connections import Connections
from ..core.ticker import PLAN_KEYS, graph_plan
from ..gpu.controller import DetailState
from ..metrics_bus import BUS_NAME, INTERFACE, OBJECT_PATH
from ..protocol import reader
from .base import FailedMonitor
from .remote_monitors import RemoteGpuController, RemoteMonitor, described_of, monitor_for
from .source import DeviceSource

log = logging.getLogger(__name__)

TIMEOUT_MS = 10_000
# Calls never start the collector: only the name watcher asks the bus to
# (``auto_start``), so a window closing after it stopped can't launch one.
NO_START = Gio.DBusCallFlags.NO_AUTO_START
UNKNOWN_METHOD = "org.freedesktop.DBus.Error.UnknownMethod"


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
        self.connection = connection
        self.clock = clock
        self.machine = machine
        self.auto_start = auto_start and not machine
        self.connected = False
        self.status = "Connecting to proccoli…"
        self._watch = 0
        self._subscriptions: list[int] = []
        # Which form the recorder is read in: the documented messages, or
        # the old one for a recorder older than them. Only that form's
        # signals are read (on the session bus another reader's form is
        # broadcast too).
        self.old_form = False
        self._refused_logged = False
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
        if not isinstance(self._monitors.get(device_id), FailedMonitor) or not self.connected:
            return False
        self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Retry",
                             GLib.Variant("(s)", (device_id,)), None, NO_START,
                             TIMEOUT_MS, None, None)
        return True

    def flush(self, then: Callable[[], None]) -> None:
        """Ask the collector to write out its buffered readings, and call
        ``then`` when it has (or at once, when it's away or doesn't know
        how), so the window's history refill includes the last seconds."""
        if not self.connected or self.connection is None or self.connection.is_closed():
            then()
            return

        def done(conn, result) -> None:
            try:
                conn.call_finish(result)
            except GLib.Error as exc:            # an older collector: refill anyway
                log.debug("collector Flush: %s", exc.message)
            then()

        self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Flush", None, None,
                             NO_START, TIMEOUT_MS, None, done)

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
        fds = Gio.UnixFDList.new()
        fds.append(fd)                       # a copy: ours is closed at once
        os.close(fd)

        def done(conn, result) -> None:
            try:
                attached = conn.call_with_unix_fd_list_finish(result)[0].unpack()[0]
            except GLib.Error as exc:
                log.info("%s: the collector didn't take the details: %s",
                         gpu.info.id, exc.message)
                attached = False
            if not attached:
                gpu._show_state(DetailState.FAILED,
                                "The recorder couldn't take the detailed statistics")

        self.connection.call_with_unix_fd_list(
            BUS_NAME, OBJECT_PATH, INTERFACE, "AttachDetail",
            GLib.Variant("(sh)", (gpu.info.id, 0)), GLib.VariantType.new("(b)"),
            NO_START, TIMEOUT_MS, fds, None, done)
        return True

    # -- lifecycle ---------------------------------------------------------------------

    def start(self, ticker=None) -> None:
        """Start watching for the collector (the ticker isn't needed: the
        collector's readings set the pace)."""
        self.started = True
        if self.connection is not None:
            self._watch_name()
        else:
            Gio.bus_get(Gio.BusType.SYSTEM if self.machine else Gio.BusType.SESSION,
                        None, self._got_bus)

    def _got_bus(self, _source, result) -> None:
        try:
            self.connection = Gio.bus_get_finish(result)
        except GLib.Error as exc:
            self._set_status(False, f"No {'system' if self.machine else 'session'} bus: "
                                    f"{exc.message}")
            return
        self._watch_name()

    def _watch_name(self) -> None:
        flags = (Gio.BusNameWatcherFlags.AUTO_START if self.auto_start
                 else Gio.BusNameWatcherFlags.NONE)
        self._watch = Gio.bus_watch_name_on_connection(
            self.connection, BUS_NAME, flags,
            lambda *_: self._appeared(), lambda *_: self._vanished())
        conn = self.connection
        self._subscriptions = [
            conn.signal_subscribe(BUS_NAME, INTERFACE, "Message", OBJECT_PATH, None,
                                  Gio.DBusSignalFlags.NONE, self._on_message),
            conn.signal_subscribe(BUS_NAME, INTERFACE, "Readings", OBJECT_PATH, None,
                                  Gio.DBusSignalFlags.NONE, self._on_readings),
            conn.signal_subscribe(BUS_NAME, INTERFACE, "DeviceAdded", OBJECT_PATH, None,
                                  Gio.DBusSignalFlags.NONE, self._on_device_added),
            conn.signal_subscribe(BUS_NAME, INTERFACE, "DeviceRemoved", OBJECT_PATH, None,
                                  Gio.DBusSignalFlags.NONE, self._on_device_removed),
        ]

    def stop(self) -> None:
        self.connections.disconnect_all()
        if self.connection is not None:
            for s in self._subscriptions:
                self.connection.signal_unsubscribe(s)
            if self.connected and not self.connection.is_closed():
                self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Unsubscribe", None,
                                     None, NO_START, TIMEOUT_MS, None, None)
        self._subscriptions = []
        if self._watch:
            Gio.bus_unwatch_name(self._watch)
            self._watch = 0
        for m in self._monitors.values():
            m.stop()

    # -- the collector comes and goes ------------------------------------------------------

    def _set_status(self, connected: bool, status: str) -> None:
        if (connected, status) != (self.connected, self.status):
            log.info("collector: %s", status)
        super()._set_status(connected, status)

    def _appeared(self) -> None:
        self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Describe", None,
                             GLib.VariantType.new("(s)"), NO_START, TIMEOUT_MS,
                             None, self._described)

    def _described(self, conn, result) -> None:
        """The devices message; a recorder older than the protocol answers
        UnknownMethod, and is read in its old form."""
        try:
            message = json.loads(conn.call_finish(result).unpack()[0])
        except GLib.Error as exc:
            if Gio.DBusError.get_remote_error(exc) == UNKNOWN_METHOD:
                log.info("the recorder predates the readings protocol: reading its old form")
                self.old_form = True
                conn.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Devices", None,
                          GLib.VariantType.new("(s)"), NO_START, TIMEOUT_MS,
                          None, self._got_devices)
                return
            self._set_status(False, f"proccoli didn't answer: {exc.message}")
            return
        except ValueError as exc:
            self._set_status(False, f"proccoli didn't answer: {exc}")
            return
        if not self._accepts(message) or not isinstance(message.get("devices"), list):
            self._set_status(False, "proccoli sent readings this window can't read: "
                                    "update Proccoli")
            return
        self.old_form = False
        self._have_devices([described_of(d) for d in message["devices"]
                            if isinstance(d, dict) and d.get("id")])
        conn.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Listen", None, None,
                  NO_START, TIMEOUT_MS, None, self._subscribed)

    def _got_devices(self, conn, result) -> None:
        try:
            devices = json.loads(conn.call_finish(result).unpack()[0])
        except (GLib.Error, ValueError) as exc:
            self._set_status(False, f"proccoli didn't answer: {exc}")
            return
        self._have_devices(devices)
        conn.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Subscribe", None, None,
                  NO_START, TIMEOUT_MS, None, self._subscribed)

    def _have_devices(self, devices: list) -> None:
        """The recorder's devices: add the new, drop the gone."""
        seen = set()
        for data in devices:
            seen.add(data["id"])
            if data["id"] not in self._monitors:
                self._add(data)
        for device_id in [i for i in self._monitors if i not in seen]:
            self._remove(device_id)

    def _accepts(self, message) -> bool:
        """Whether this window reads ``message``; another major version is
        logged once and ignored."""
        if reader.accepts(message):
            return True
        if not self._refused_logged:
            self._refused_logged = True
            log.warning("ignoring a recorder message of another protocol version: %s",
                        message.get("protocol") if isinstance(message, dict) else None)
        return False

    def _subscribed(self, conn, result) -> None:
        """Connected once the collector has us down for readings."""
        try:
            conn.call_finish(result)
        except GLib.Error as exc:
            self._set_status(False, f"proccoli didn't answer: {exc.message}")
            return
        self._set_status(True, "Receiving readings from proccoli")

    def _vanished(self) -> None:
        self._set_status(False, "Not receiving readings: the machine's recorder isn't "
                                "running" if self.machine else
                                "Not receiving readings: proccoli isn't running")

    def reconnect(self) -> None:
        """*Try Again*: watch afresh (and ask the bus to start it)."""
        if self.connection is None:
            return
        if self._watch:
            Gio.bus_unwatch_name(self._watch)
        for s in self._subscriptions:
            self.connection.signal_unsubscribe(s)
        self._watch_name()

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

    def _on_message(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if self.old_form:
            return
        try:
            message = json.loads(params.unpack()[0])
        except ValueError:
            return
        if not self._accepts(message):
            return
        kind = message["type"]
        if kind == "readings":
            found = message.get("devices")
            now = self.clock()
            self.readings += 1
            for device_id, data in (found.items() if isinstance(found, dict) else ()):
                monitor = self._monitors.get(device_id)
                if isinstance(monitor, RemoteMonitor):
                    monitor.feed_message(data, now)
        elif kind == "device-added" and isinstance(message.get("device"), dict) \
                and message["device"].get("id"):
            self._device_added(described_of(message["device"]))
        elif kind == "device-removed" and isinstance(message.get("id"), str):
            self._remove(message["id"])

    def _on_device_added(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if self.old_form:
            self._device_added(json.loads(params.unpack()[0]))

    def _on_device_removed(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if self.old_form:
            self._remove(params.unpack()[0])

    def _on_readings(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if not self.old_form:
            return
        _time_ms, _mono, text = params.unpack()
        now = self.clock()
        self.readings += 1
        for device_id, data in json.loads(text).items():
            monitor = self._monitors.get(device_id)
            if isinstance(monitor, RemoteMonitor):
                monitor.feed(data, now)

    def _on_plan_changed(self) -> None:
        plan = graph_plan(self.settings)
        for m in self._monitors.values():
            m.set_history_plan(*plan)

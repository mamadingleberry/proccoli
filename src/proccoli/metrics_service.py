"""The collector's D-Bus service: every
reading ``proccoli`` takes, for the window (and ``--watch``).

On the session bus as the app ID plus ``.Metrics`` (``BUS_NAME``), or,
for the machine recorder (``proccoli --system``), on the system bus,
where a D-Bus policy lets only the ``proccoli`` user own the name and the
``proccoli`` group talk to it:

- ``Devices() → s``: every device (JSON list: id, kind, name, description,
  icon, properties);
- ``Subscribe()`` / ``Unsubscribe()``: start or stop ``Readings`` for the
  caller; the service watches the caller's bus name and forgets it when it
  leaves, so with nobody subscribed nothing is encoded or sent;
- ``Readings(x time_ms, d monotonic, s readings)`` (signal, each update):
  ``{device id: {"snapshot": …, "gpu": {…}}}`` with snapshots encoded by
  ``devices/snapshot_codec``; a GPU adds its Details state, sample and
  per-process use;
- ``DeviceAdded(s device)``, ``DeviceRemoved(s id)`` (signals);
- ``Status() → s``: version, protocol version, update interval, history
  state;
- ``Describe() → s``, ``Listen()``, ``Message(s message)`` (signal): the
  same in the documented, versioned form (``protocol``,
  ``docs/design/PROTOCOL.md``), for readers without Proccoli's classes
  (``--watch``, the browser view): ``Describe`` is the ``devices``
  message, and after ``Listen`` each update is a ``readings`` message and
  devices coming and going are ``device-added`` and ``device-removed``.
  ``Unsubscribe`` stops both forms;
- ``Flush()``: write out the buffered readings now, so a window that is
  about to refill its graphs from the history finds the last seconds;
- ``Retry(s id) → b``: try a device that failed again;
- ``AttachDetail(s id, h stream) → b``: a detail source the window started after
  the password (a Unix file descriptor; root only on the system bus).

Payloads are JSON strings: one exact round trip for ``None``, nested
dataclasses and lists, which plain ``a{sv}`` can't carry (it has no
null). The bus connection, name owning and name watching are injected,
so tests run it on a private bus (a ``dbus-daemon`` of their own).
"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Callable, Optional

from gi.repository import Gio, GLib

from . import __version__
from .metrics_bus import BUS_NAME, INTERFACE, OBJECT_PATH
from mamadingleberry_app.core.connections import Connections
from .devices import snapshot_codec
from .protocol import messages

log = logging.getLogger(__name__)

INTROSPECTION = f"""
<node>
  <interface name="{INTERFACE}">
    <method name="Devices"><arg type="s" direction="out" name="devices"/></method>
    <method name="Describe"><arg type="s" direction="out" name="devices"/></method>
    <method name="Subscribe"/>
    <method name="Listen"/>
    <method name="Unsubscribe"/>
    <method name="Flush"/>
    <method name="Status"><arg type="s" direction="out" name="status"/></method>
    <method name="Retry"><arg type="s" direction="in" name="id"/>
      <arg type="b" direction="out" name="retried"/></method>
    <method name="AttachDetail"><arg type="s" direction="in" name="id"/>
      <arg type="h" direction="in" name="stream"/>
      <arg type="b" direction="out" name="attached"/></method>
    <signal name="Readings">
      <arg type="x" name="time_ms"/><arg type="d" name="monotonic"/>
      <arg type="s" name="readings"/>
    </signal>
    <signal name="DeviceAdded"><arg type="s" name="device"/></signal>
    <signal name="DeviceRemoved"><arg type="s" name="id"/></signal>
    <signal name="Message"><arg type="s" name="message"/></signal>
  </interface>
</node>
"""


def device_info(monitor) -> dict:
    """What the window needs to build a device's page and sidebar entry:
    each monitor describes itself (``Monitor.describe``)."""
    return monitor.describe(snapshot_codec.encode)


def reading(monitor) -> Optional[dict]:
    """A device's latest reading (``Monitor.reading``), or None."""
    return monitor.reading(snapshot_codec.encode)


# On the system bus, callers are other people (members of the proccoli
# group): at most this many subscribers, and one Retry per caller per
# interval, so one member can't make the recorder rescan or send without end.
MAX_SUBSCRIBERS = 64
OLD, MESSAGES = "old", "messages"       # the two forms a subscriber can ask for
RETRY_INTERVAL_S = 10.0


class CallLimiter:
    """At most one call per ``interval_s`` per caller (bus name)."""

    def __init__(self, interval_s: float = RETRY_INTERVAL_S,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.interval_s = interval_s
        self.clock = clock
        self._last: dict[str, float] = {}

    def allow(self, caller: str) -> bool:
        now = self.clock()
        last = self._last.get(caller)
        if last is not None and now - last < self.interval_s:
            return False
        self._last[caller] = now
        if len(self._last) > 4 * MAX_SUBSCRIBERS:        # forget the oldest callers
            for name in sorted(self._last, key=self._last.get)[:MAX_SUBSCRIBERS]:
                del self._last[name]
        return True


def watch_machine_recorder(appeared: Callable[[Optional[int]], None]) -> Callable[[], None]:
    """Call ``appeared(pid)`` when the machine recorder serves ``BUS_NAME``
    on the system bus (at once if it already does); returns a function
    that stops watching. Without a system bus, nothing happens."""
    def on_appeared(connection, _name, _owner) -> None:
        appeared(owner_pid(connection))
    watch = Gio.bus_watch_name(Gio.BusType.SYSTEM, BUS_NAME, Gio.BusNameWatcherFlags.NONE,
                               on_appeared, None)
    return lambda: Gio.bus_unwatch_name(watch)


def caller_uid(connection: Gio.DBusConnection, sender: str) -> Optional[int]:
    """The user ID of ``sender`` on ``connection``, as the bus daemon
    knows it (it can't be faked by the caller); None if it won't say."""
    try:
        reply = connection.call_sync(
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
            "GetConnectionUnixUser", GLib.Variant("(s)", (sender,)),
            GLib.VariantType("(u)"), Gio.DBusCallFlags.NONE, 1000, None)
    except GLib.Error:
        return None
    return reply.unpack()[0]


def owner_pid(connection: Gio.DBusConnection, name: str = BUS_NAME) -> Optional[int]:
    """The process ID of ``name``'s owner on ``connection``, or None (no
    owner, or the bus won't say). Asked of the bus daemon itself, so it
    can't wait on this process."""
    try:
        reply = connection.call_sync(
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
            "GetConnectionUnixProcessID", GLib.Variant("(s)", (name,)),
            GLib.VariantType("(u)"), Gio.DBusCallFlags.NONE, 1000, None)
    except GLib.Error:
        return None
    return reply.unpack()[0]


class MetricsService:
    def __init__(self, devices, ticker, store=None, settings=None,
                 wall_clock: Callable[[], float] = time.time,
                 on_superseded: Optional[Callable[[Optional[int]], None]] = None) -> None:
        """``on_superseded(pid)``: called when another process already
        serves ``BUS_NAME`` (``pid`` is its process ID, None if the bus
        can't say), so this one has nothing to do."""
        self.devices = devices
        self.on_superseded = on_superseded
        self.ticker = ticker
        self.store = store
        self.settings = settings
        self.wall_clock = wall_clock
        self.connection: Optional[Gio.DBusConnection] = None
        self.subscribers: dict[str, int] = {}        # bus name -> name watch id
        # Which form each subscriber asked for: OLD (Subscribe: the
        # window's) and MESSAGES (Listen: the documented one), or both.
        self.forms: dict[str, set[str]] = {}
        # On the system bus, signals go to subscribers only: a broadcast
        # would reach people outside the proccoli group too.
        self.unicast = False
        self.retries = CallLimiter()
        self.sent = 0
        self._registration = 0
        self._owner = 0
        self.connections = Connections()
        self._node = Gio.DBusNodeInfo.new_for_xml(INTROSPECTION)

    # -- the bus ---------------------------------------------------------------------

    def start(self, connection: Optional[Gio.DBusConnection] = None,
              bus_type: Gio.BusType = Gio.BusType.SESSION) -> None:
        """Own the name on ``connection`` (tests) or on the ``bus_type``
        bus (the session bus; the system bus for the machine recorder)."""
        self.unicast = bus_type == Gio.BusType.SYSTEM
        c = self.connections
        c.connect(self.ticker, "tick", lambda *_: self.send_readings())
        c.connect(self.devices, "device-added", lambda _d, m: self._device_added(m))
        c.connect(self.devices, "device-removed", lambda _d, i: self._device_removed(i))
        if connection is not None:
            self._acquired(connection)
            self._owner = Gio.bus_own_name_on_connection(
                connection, BUS_NAME, Gio.BusNameOwnerFlags.NONE,
                lambda *_: log.info("serving readings as %s", BUS_NAME),
                lambda conn, _n: self._name_lost(conn))
            return
        self._owner = Gio.bus_own_name(
            bus_type, BUS_NAME, Gio.BusNameOwnerFlags.NONE,
            lambda conn, _n: self._acquired(conn),
            lambda *_: log.info("serving readings as %s", BUS_NAME),
            lambda conn, _n: self._name_lost(conn))

    def _name_lost(self, connection) -> None:
        """The name is someone else's, or there's no bus. With a bus,
        another recorder serves the readings: say which and hand over."""
        if connection is None or connection.is_closed():
            log.warning("can't serve %s: no bus, or not allowed on it", BUS_NAME)
            return
        pid = owner_pid(connection)
        log.info("another recorder (PID %s) already serves %s",
                 pid if pid is not None else "unknown", BUS_NAME)
        if self.on_superseded is not None:
            self.on_superseded(pid)

    def _acquired(self, connection) -> None:
        self.connection = connection
        self._registration = connection.register_object(
            OBJECT_PATH, self._node.interfaces[0], self._method_call, None, None)

    def stop(self) -> None:
        self.connections.disconnect_all()
        for watch in self.subscribers.values():
            Gio.bus_unwatch_name(watch)
        self.subscribers.clear()
        self.forms.clear()
        if self.connection is not None and self._registration:
            self.connection.unregister_object(self._registration)
            self._registration = 0
        if self._owner:
            Gio.bus_unown_name(self._owner)
            self._owner = 0

    # -- methods ------------------------------------------------------------------------

    def _method_call(self, connection, sender, _path, _iface, method, params, invocation):
        if method == "Devices":
            invocation.return_value(GLib.Variant("(s)", (json.dumps(
                [device_info(m) for m in self.devices.monitors()]),)))
        elif method == "Describe":
            invocation.return_value(GLib.Variant("(s)", (messages.dumps(messages.devices(
                [device_info(m) for m in self.devices.monitors()])),)))
        elif method in ("Subscribe", "Listen") and self.unicast \
                and sender not in self.subscribers \
                and len(self.subscribers) >= MAX_SUBSCRIBERS:
            log.warning("too many subscribers: refusing %s", sender)
            invocation.return_dbus_error("org.freedesktop.DBus.Error.LimitsExceeded",
                                         "Too many readers")
        elif method == "Retry" and self.unicast and not self.retries.allow(sender):
            invocation.return_value(GLib.Variant("(b)", (False,)))
        elif method in ("Subscribe", "Listen"):
            # write out what's buffered (up to COMMIT_EVERY_S) before
            # the window fills its graphs from the history, or it shows those
            # seconds as a gap (and as time nothing was recording).
            if self.store is not None:
                self.store.commit()
            if sender not in self.subscribers:
                self.subscribers[sender] = Gio.bus_watch_name_on_connection(
                    connection, sender, Gio.BusNameWatcherFlags.NONE, None,
                    lambda _c, name: self._unsubscribe(name))
                log.info("readings for %s", sender)
            self.forms.setdefault(sender, set()).add(OLD if method == "Subscribe" else MESSAGES)
            invocation.return_value(None)
        elif method == "Flush":
            if self.store is not None:
                self.store.commit()
            invocation.return_value(None)
        elif method == "Unsubscribe":
            self._unsubscribe(sender)
            invocation.return_value(None)
        elif method == "Status":
            invocation.return_value(GLib.Variant("(s)", (messages.dumps(self.status()),)))
        elif method == "Retry":
            device_id = params.unpack()[0]
            retried = bool(self.devices.retry(device_id))
            invocation.return_value(GLib.Variant("(b)", (retried,)))
        elif method == "AttachDetail":
            invocation.return_value(GLib.Variant("(b)", (self._attach_detail(
                invocation, *params.unpack()),)))
        else:
            invocation.return_dbus_error("org.freedesktop.DBus.Error.UnknownMethod", method)

    def _attach_detail(self, invocation, device_id: str, index: int) -> bool:
        """A GPU's detail source that needs administrator rights: the
        window asked for the password, started it, and sends its output
        here to be read and recorded like any other. On the system bus
        only root may: any group member could otherwise feed the machine's
        history readings everyone sees (the bus policy says so too)."""
        fds = invocation.get_message().get_unix_fd_list()
        if fds is None or not 0 <= index < fds.get_length():
            return False
        if self.unicast:
            uid = caller_uid(invocation.get_connection(), invocation.get_sender())
            if uid != 0:
                log.warning("%s: detailed statistics refused from uid %s: only root may "
                            "hand the machine's recorder a stream", device_id, uid)
                return False
        fd = fds.get(index)                     # our own copy
        monitor = self.devices.monitor(device_id)
        if monitor is None:
            os.close(fd)
            return False
        log.info("%s: detailed statistics from the window's stream", device_id)
        return bool(monitor.attach_detail(fd))

    def _unsubscribe(self, name: str) -> None:
        watch = self.subscribers.pop(name, None)
        self.forms.pop(name, None)
        if watch is not None:
            Gio.bus_unwatch_name(watch)
            log.info("no more readings for %s", name)

    def status(self) -> dict:
        from mamadingleberry_app.core.ticker import update_interval_ms
        out = messages.status({"version": __version__,
                               "devices": len(self.devices.monitors()),
                               "subscribers": len(self.subscribers)})
        if self.settings is not None:
            out["update_interval_ms"] = update_interval_ms(self.settings)
            out["history"] = bool(self.settings.get("history"))
        if self.store is not None:
            out["writing"] = bool(self.store.writer and self.store.session is not None)
            out["session"] = self.store.session
        return out

    # -- signals ------------------------------------------------------------------------

    def wants(self, form: str) -> list[str]:
        """The subscribers that asked for ``form``."""
        return [name for name, forms in self.forms.items() if form in forms]

    def _emit(self, signal: str, params: GLib.Variant, form: Optional[str] = None) -> None:
        """Send ``signal``: on the system bus to each subscriber (that asked
        for ``form``), on the session bus to everyone (once someone asked
        for ``form``)."""
        if self.connection is None or not self._registration:
            return
        wanting = list(self.subscribers) if form is None else self.wants(form)
        if self.unicast:
            destinations = wanting
        else:
            destinations = [None] if form is None or wanting else []
        for destination in destinations:
            self.connection.emit_signal(destination, OBJECT_PATH, INTERFACE, signal, params)

    def _message(self, data: dict) -> None:
        self._emit("Message", GLib.Variant("(s)", (messages.dumps(data),)), MESSAGES)

    def _device_added(self, monitor) -> None:
        described = device_info(monitor)
        self._emit("DeviceAdded", GLib.Variant("(s)", (json.dumps(described),)))
        self._message(messages.device_added(described))

    def _device_removed(self, device_id: str) -> None:
        self._emit("DeviceRemoved", GLib.Variant("(s)", (device_id,)))
        self._message(messages.device_removed(device_id))

    def send_readings(self) -> bool:
        """After each update (the devices refresh first: they connected to
        the ticker earlier): every device's reading, to subscribers only."""
        old, new = self.wants(OLD), self.wants(MESSAGES)
        if not old and not new:
            return False
        time_ms = int(round(self.wall_clock() * 1000))
        monitors = self.devices.monitors()
        if old:
            payload = {}
            for monitor in monitors:
                data = reading(monitor)
                if data is not None:
                    payload[monitor.info.id] = data
            self._emit("Readings", GLib.Variant("(xds)", (
                time_ms, time.monotonic(), json.dumps(payload, separators=(",", ":")))), OLD)
        if new:
            found = {}
            for monitor in monitors:
                data = monitor.message_reading()
                if data is not None:
                    found[monitor.info.id] = data
            self._message(messages.readings(time_ms, found))
        self.sent += 1
        return True

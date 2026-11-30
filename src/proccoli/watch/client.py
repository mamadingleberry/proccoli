"""The running recorder, seen from ``proccoli --watch``.

``WatchClient`` asks the recorder for its devices, subscribes to its
readings and follows devices coming and going, all in the documented
form (``protocol``), so the device classes are never loaded: on a small
computer they'd cost more memory than everything else here. A recorder
older than that form is read in its old one, turned into the same
messages. It watches the bus name,
so a recorder that starts (or restarts) after ``--watch`` is picked up,
and one that stops is reported. ``print_updates`` is the plain output
on top of it: a line per update, for pipes, files and ``--plain``.
"""

from __future__ import annotations

import json
import logging
from typing import Callable, Optional

from gi.repository import Gio, GLib

from ..metrics_bus import BUS_NAME, INTERFACE, OBJECT_PATH
from ..protocol import messages, reader
from ..protocol.reader import Reading, gpu_use  # noqa: F401  what --watch shows

UNKNOWN_METHOD = "org.freedesktop.DBus.Error.UnknownMethod"

log = logging.getLogger(__name__)

START_HINT = "systemctl --user start proccoli"


class WatchClient:
    """Callbacks (each optional):

    - ``on_devices(list_of_device_dicts)``: the recorder appeared and
      said what it reads (the ``devices`` message's devices);
    - ``on_readings(time_ms, {device_id: Reading})``: an update;
    - ``on_raw(time_ms, json_text)``: the same update as a ``readings``
      message's text, for a client that passes it on (the web view);
    - ``on_added(device_dict)``, ``on_removed(device_id)``;
    - ``on_gone()``: no recorder on the bus (at start, or it stopped).
    """

    def __init__(self, connection: Gio.DBusConnection, *,
                 on_devices: Callable[[list], None] = lambda _d: None,
                 on_readings: Optional[Callable[[int, dict], None]] = None,
                 on_raw: Optional[Callable[[int, str], None]] = None,
                 on_added: Callable[[dict], None] = lambda _d: None,
                 on_removed: Callable[[str], None] = lambda _i: None,
                 on_gone: Callable[[], None] = lambda: None) -> None:
        self.connection = connection
        self.on_devices = on_devices
        self.on_readings = on_readings
        self.on_raw = on_raw
        self.on_added = on_added
        self.on_removed = on_removed
        self.on_gone = on_gone
        self.running = False
        self.old_form = False               # a recorder older than the protocol
        self._refused: set = set()           # versions already said we can't read
        # Each process's GPU use (percent, all GPUs together) in the last
        # update: the recorder reads it, so --watch doesn't.
        self.gpu_use: dict[int, float] = {}
        self._signals: list[int] = []
        self._watch = 0

    def start(self) -> None:
        c = self.connection
        for name, handler in (("Message", self._message), ("Readings", self._old_readings),
                              ("DeviceAdded", self._old_added),
                              ("DeviceRemoved", self._old_removed)):
            self._signals.append(c.signal_subscribe(
                BUS_NAME, INTERFACE, name, OBJECT_PATH, None,
                Gio.DBusSignalFlags.NONE, handler))
        self._watch = Gio.bus_watch_name_on_connection(
            c, BUS_NAME, Gio.BusNameWatcherFlags.NONE,
            lambda *_a: self._appeared(), lambda *_a: self._vanished())

    def stop(self) -> None:
        for sid in self._signals:
            self.connection.signal_unsubscribe(sid)
        self._signals.clear()
        if self._watch:
            Gio.bus_unwatch_name(self._watch)
            self._watch = 0

    # -- the name -------------------------------------------------------------------

    def _appeared(self) -> None:
        self._call("Describe", self._described)

    def _call(self, method: str, done: Optional[Callable] = None) -> None:
        reply_type = GLib.VariantType.new("(s)") if done is not None else None
        self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, method, None, reply_type,
                             Gio.DBusCallFlags.NONE, 5000, None, done)

    def _described(self, conn, result) -> None:
        try:
            reply = conn.call_finish(result)
        except GLib.Error as exc:
            if Gio.DBusError.get_remote_error(exc) == UNKNOWN_METHOD:
                log.debug("the recorder predates the documented form: reading its old one")
                self._call("Devices", self._old_devices)
            else:
                log.debug("the recorder didn't answer: %s", exc.message)
                self._vanished()
            return
        self.old_form = False
        message = self._parse(reply.unpack()[0])
        if message is None:
            self._vanished()
            return
        self.running = True
        self.on_devices(message.get("devices") or [])
        self._call("Listen")

    def _old_devices(self, conn, result) -> None:
        try:
            reply = conn.call_finish(result)
        except GLib.Error as exc:
            log.debug("the recorder didn't answer: %s", exc.message)
            self._vanished()
            return
        self.old_form = True
        self.running = True
        self.on_devices(reader.from_old_devices(json.loads(reply.unpack()[0]))["devices"])
        self._call("Subscribe")

    def _vanished(self) -> None:
        self.running = False
        self.gpu_use = {}
        self.on_gone()

    # -- signals --------------------------------------------------------------------

    def _parse(self, text: str) -> Optional[dict]:
        """The message in ``text``, or None (and said once) for a version
        this reader can't read."""
        try:
            message = json.loads(text)
        except ValueError:
            return None
        if reader.accepts(message):
            return message
        version = str(message.get("protocol")) if isinstance(message, dict) else "?"
        if version not in self._refused:
            self._refused.add(version)
            log.warning("the recorder speaks protocol %s; this reader understands %s.x",
                        version, messages.VERSION[0])
        return None

    def _message(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if self.old_form:
            return
        text = params.unpack()[0]
        message = self._parse(text)
        if message is None:
            return
        kind = message["type"]
        if kind == "readings":
            self._readings(message, text)
        elif kind == "device-added" and isinstance(message.get("device"), dict):
            self.on_added(message["device"])
        elif kind == "device-removed" and "id" in message:
            self.on_removed(str(message["id"]))

    def _readings(self, message: dict, text: str) -> None:
        time_ms = int(message.get("time") or 0)
        self.gpu_use = gpu_use(message)
        if self.on_raw is not None:
            self.on_raw(time_ms, text)
        if self.on_readings is not None:
            self.on_readings(time_ms, reader.readings(message))

    # A recorder older than the protocol: the same, from its old signals.

    def _old_readings(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if not self.old_form:
            return
        time_ms, _mono, text = params.unpack()
        message = reader.from_old_readings(time_ms, json.loads(text))
        self._readings(message, messages.dumps(message))

    def _old_added(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if self.old_form:
            self.on_added(messages.device(json.loads(params.unpack()[0])))

    def _old_removed(self, _c, _sender, _path, _iface, _signal, params) -> None:
        if self.old_form:
            self.on_removed(params.unpack()[0])


def reading_label(snap) -> str:
    """A device's reading in a few words: its usage text, its percentage,
    else its detail text."""
    if snap.usage_text:
        return snap.usage_text
    if snap.usage is not None:
        return f"{snap.usage:.0f} %"
    return snap.detail_text or "–"


def emit_line(print_line: Callable[[str], None], text: str) -> None:
    """One line of plain output: device and tool text may carry control
    characters, which a terminal would obey."""
    from ..core.textsafe import single_line
    print_line(single_line(text))


def print_updates(print_line: Callable[[str], None] = print, loop=None,
                  connection: Optional[Gio.DBusConnection] = None, count: int = 0) -> int:
    """Print a line per update the running recorder sends (``count``:
    stop after that many; 0: until Ctrl+C). Waits for a recorder that
    isn't running yet. Returns how many updates were printed. Calls are
    asynchronous, so it also works in the recorder's own process (tests)."""
    from ..core.units import iso_utc
    if connection is None:
        from ..metrics_bus import recorder_connection
        connection = recorder_connection()
    loop = loop or GLib.MainLoop()
    names: dict[str, str] = {}
    seen = [0]

    def devices(found: list) -> None:
        names.clear()
        names.update({d["id"]: d.get("name", d["id"]) for d in found})
        emit_line(print_line, f"{len(names)} devices: " + ", ".join(names))

    def readings(time_ms: int, snaps: dict) -> None:
        parts = [f"{names.get(i, i)} {reading_label(s)}" for i, s in snaps.items()]
        emit_line(print_line, f"{iso_utc(time_ms / 1000)}  " + " · ".join(parts))
        seen[0] += 1
        if count and seen[0] >= count:
            loop.quit()

    def added(device: dict) -> None:
        names[device["id"]] = device.get("name", device["id"])
        emit_line(print_line, f"added: {device['id']}")

    def removed(device_id: str) -> None:
        names.pop(device_id, None)
        emit_line(print_line, f"removed: {device_id}")

    client = WatchClient(connection, on_devices=devices, on_readings=readings,
                         on_added=added, on_removed=removed,
                         on_gone=lambda: emit_line(
                             print_line,
                             f"proccoli isn't running; waiting for it ({START_HINT})"))
    client.start()
    try:
        loop.run()
    finally:
        client.stop()
    return seen[0]

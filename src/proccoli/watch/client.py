"""The running recorder, seen from ``proccoli --watch``.

``WatchClient`` asks the recorder for its devices, subscribes to its
readings and follows devices coming and going. It watches the bus name,
so a recorder that starts (or restarts) after ``--watch`` is picked up,
and one that stops is reported. ``print_updates`` is the plain output
on top of it: a line per update, for pipes, files and ``--plain``.
"""

from __future__ import annotations

import json
import logging
from typing import Callable, NamedTuple, Optional

from gi.repository import Gio, GLib

from ..metrics_bus import BUS_NAME, INTERFACE, OBJECT_PATH

log = logging.getLogger(__name__)

START_HINT = "systemctl --user start proccoli"


class Reading(NamedTuple):
    """The part of a device's snapshot ``--watch`` shows. Read straight
    from the JSON, so the device classes are never loaded: on a small
    computer they'd cost more memory than everything else here."""
    usage: Optional[float] = None     # percent; None: the device has none
    usage_text: str = ""
    detail_text: str = ""

    @classmethod
    def from_json(cls, data) -> "Reading":
        data = data if isinstance(data, dict) else {}
        usage = data.get("usage")
        return cls(float(usage) if isinstance(usage, (int, float)) else None,
                   str(data.get("usage_text") or ""), str(data.get("detail_text") or ""))


class WatchClient:
    """Callbacks (each optional):

    - ``on_devices(list_of_device_dicts)``: the recorder appeared and
      said what it reads (``Monitor.describe``'s dicts);
    - ``on_readings(time_ms, {device_id: Reading})``: an update;
    - ``on_raw(time_ms, json_text)``: the same update as the recorder
      sent it, for a client that passes it on unread (the web view);
      when it's the only one given, the update is never parsed;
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
        # Each process's GPU use (percent, all GPUs together) in the last
        # update: the recorder reads it, so --watch doesn't.
        self.gpu_use: dict[int, float] = {}
        self._signals: list[int] = []
        self._watch = 0

    def start(self) -> None:
        c = self.connection
        for name, handler in (("Readings", self._readings), ("DeviceAdded", self._added),
                              ("DeviceRemoved", self._removed)):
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
        self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Devices", None,
                             GLib.VariantType.new("(s)"), Gio.DBusCallFlags.NONE, 5000,
                             None, self._got_devices)

    def _got_devices(self, conn, result) -> None:
        try:
            reply = conn.call_finish(result)
        except GLib.Error as exc:
            log.debug("the recorder didn't answer: %s", exc.message)
            self._vanished()
            return
        self.running = True
        self.on_devices(json.loads(reply.unpack()[0]))
        conn.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Subscribe", None, None,
                  Gio.DBusCallFlags.NONE, 5000, None, None)

    def _vanished(self) -> None:
        self.running = False
        self.gpu_use = {}
        self.on_gone()

    # -- signals --------------------------------------------------------------------

    def _readings(self, _c, _sender, _path, _iface, _signal, params) -> None:
        time_ms, _mono, text = params.unpack()
        if self.on_raw is not None:
            self.on_raw(time_ms, text)
        if self.on_readings is None and self.on_raw is not None:
            return
        payload = json.loads(text)
        self.gpu_use = gpu_use(payload)
        if self.on_readings is not None:
            self.on_readings(time_ms, {device_id: Reading.from_json(data.get("snapshot"))
                                       for device_id, data in payload.items()})

    def _added(self, _c, _sender, _path, _iface, _signal, params) -> None:
        self.on_added(json.loads(params.unpack()[0]))

    def _removed(self, _c, _sender, _path, _iface, _signal, params) -> None:
        self.on_removed(params.unpack()[0])


def gpu_use(payload: dict) -> dict[int, float]:
    """``{pid: percent}`` from a ``Readings`` payload: each GPU's
    per-process use, added up and capped at 100 % as the window does."""
    out: dict[int, float] = {}
    for data in payload.values():
        processes = (data.get("gpu") or {}).get("processes") or {}
        for pid, usage in processes.items():
            if not str(pid).isdigit() or not isinstance(usage, dict):
                continue
            value = usage.get("usage")
            if isinstance(value, (int, float)):
                out[int(pid)] = min(out.get(int(pid), 0.0) + value, 100.0)
    return out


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

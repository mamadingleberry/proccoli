"""The running recorder, seen from ``proccoli --watch``.

``WatchClient`` is ``--watch``'s (and the browser view's) layer on the
shared ``client.RecorderClient``, which finds the recorder, follows it
stopping and starting, and hands on its documented messages
(``protocol``), turning an older recorder's old form into the same
messages. The device classes are never loaded: on a small computer
they'd cost more memory than everything else here. ``print_updates`` is
the plain output on top of it: a line per update, for pipes, files and
``--plain``.
"""

from __future__ import annotations

import logging
from typing import Callable, Optional

from gi.repository import Gio, GLib

from ..client.recorder import RecorderClient
from ..client.transports import DBusTransport
from ..protocol import reader
from ..protocol.reader import Reading, gpu_use  # noqa: F401  what --watch shows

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
        # Each process's GPU use (percent, all GPUs together) in the last
        # update: the recorder reads it, so --watch doesn't.
        self.gpu_use: dict[int, float] = {}
        self.client = RecorderClient(DBusTransport(connection), on_devices=self._devices,
                                     on_message=self._message, on_status=self._status)

    @property
    def old_form(self) -> bool:
        """Whether the recorder is older than the protocol."""
        return self.client.old_form

    def start(self) -> None:
        self.client.start()

    def stop(self) -> None:
        self.client.stop()

    def _devices(self, devices: list) -> None:
        self.running = True
        self.on_devices(devices)

    def _status(self, connected: bool, _reason: str, _detail: str) -> None:
        if not connected:
            self.running = False
            self.gpu_use = {}
            self.on_gone()

    def _message(self, message: dict, text: str) -> None:
        kind = message["type"]
        if kind == "readings":
            time_ms = int(message.get("time") or 0)
            self.gpu_use = gpu_use(message)
            if self.on_raw is not None:
                self.on_raw(time_ms, text)
            if self.on_readings is not None:
                self.on_readings(time_ms, reader.readings(message))
        elif kind == "device-added":
            self.on_added(message["device"])
        elif kind == "device-removed":
            self.on_removed(message["id"])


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
    from mamadingleberry_app.core.textsafe import single_line
    print_line(single_line(text))


def print_updates(print_line: Callable[[str], None] = print, loop=None,
                  connection: Optional[Gio.DBusConnection] = None, count: int = 0) -> int:
    """Print a line per update the running recorder sends (``count``:
    stop after that many; 0: until Ctrl+C). Waits for a recorder that
    isn't running yet. Returns how many updates were printed. Calls are
    asynchronous, so it also works in the recorder's own process (tests)."""
    from mamadingleberry_app.core.units import iso_utc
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

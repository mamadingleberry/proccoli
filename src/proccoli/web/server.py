"""The web view's server: libsoup on the GLib main loop, the loop the
recorder's D-Bus client already runs on, so there are no threads.

It knows nothing of D-Bus: ``run`` feeds it the recorder's devices and
readings (``set_devices``, ``readings``, ``recorder_gone``), and it hands
them to every open page. The history and the process table are read
only when a page asks.
"""

from __future__ import annotations

import json
import logging
import mimetypes
import time
from pathlib import Path
from typing import Callable, Optional

import gi

gi.require_version("Soup", "3.0")
from gi.repository import Gio, GLib, Soup  # noqa: E402

from . import api  # noqa: E402
from .access import SESSION_PATH, Gate  # noqa: E402

log = logging.getLogger(__name__)

STATIC = Path(__file__).with_name("static")
# Every answer: nothing from another site, no framing, no guessing types,
# no address passed on to links.
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; "
                               "connect-src 'self'; img-src 'self'; base-uri 'none'; "
                               "form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}
KEEPALIVE_S = 25            # a comment down each stream, so closed tabs are noticed
PROCESSES_KEPT_S = 30       # the process table is let go this long after its last reader
RETRY_MS = 3000             # how soon a page's stream reconnects


class WebServer:
    """``history``: returns a read-only ``HistoryDb`` (or None when
    there's no history yet); ``processes``: a ``ProcessMonitor``
    (``acquire``, ``release``, ``refresh(now)``, ``processes``), or None
    to show none; ``guide``: the user guide (``guide.Guide``), or None
    when it isn't installed; ``idle_s``: call ``on_idle`` after this long
    with no request and no open page (None: never)."""

    def __init__(self, gate: Gate, *, history: Callable[[], object],
                 processes=None, static: Path = STATIC, guide=None,
                 now_ms: Callable[[], int] = lambda: int(time.time() * 1000),
                 monotonic: Callable[[], float] = time.monotonic,
                 timeout_add: Callable = GLib.timeout_add_seconds,
                 source_remove: Callable = GLib.source_remove,
                 idle_s: Optional[float] = None,
                 on_idle: Callable[[], None] = lambda: None,
                 process_interval_s: float = 2.0) -> None:
        self.gate = gate
        self.history = history
        self.processes = processes
        self.guide = guide
        self.now_ms = now_ms
        self.monotonic = monotonic
        self.timeout_add = timeout_add
        self.source_remove = source_remove
        self.idle_s = idle_s
        self.on_idle = on_idle
        self.process_interval_s = process_interval_s
        self.files = {p.name: p for p in sorted(static.iterdir()) if p.is_file()}
        self.devices: list[dict] = []
        self.running = False
        self.streams: list[Soup.ServerMessage] = []
        self.last_request = monotonic()
        self._last_payload = ""             # the latest readings message, as it came
        self._processes_held = False
        self._processes_read = 0.0          # when the table was last refreshed
        self._processes_asked = 0.0         # when a page last asked for it
        self._timer = 0
        self.server = Soup.Server()
        self.server.add_handler(None, self._handle)

    # -- listening ----------------------------------------------------------------------

    def listen(self, port: int) -> int:
        """Listen on 127.0.0.1 (``port`` 0: any free one); the port."""
        self.server.listen_local(port, Soup.ServerListenOptions.IPV4_ONLY)
        return self.port()

    def listen_socket(self, socket: Gio.Socket) -> int:
        """Serve a socket already listening (systemd's)."""
        self.server.listen_socket(socket, 0)
        return self.port()

    def port(self) -> int:
        uris = self.server.get_uris()
        return uris[0].get_port() if uris else 0

    def start(self) -> None:
        self._timer = self.timeout_add(KEEPALIVE_S, self._housekeeping)

    def stop(self) -> None:
        if self._timer:
            self.source_remove(self._timer)
            self._timer = 0
        self._release_processes()
        self.server.disconnect()
        self.streams.clear()

    # -- what the recorder says ---------------------------------------------------------

    def set_devices(self, devices: list) -> None:
        self.devices = list(devices)
        self.running = True
        self._send(api.event("devices", api.devices_json(self.devices, True).decode()))

    def device_added(self, device: dict) -> None:
        self.set_devices([d for d in self.devices if d.get("id") != device.get("id")] + [device])

    def device_removed(self, device_id: str) -> None:
        self.set_devices([d for d in self.devices if d.get("id") != device_id])

    def readings(self, _time_ms: int, message_text: str) -> None:
        """A ``readings`` message from the recorder: passed on unread."""
        self._last_payload = message_text
        if self.streams:
            self._send(api.readings_event(message_text))

    def recorder_gone(self) -> None:
        self.running = False
        self._last_payload = ""
        self._send(api.event("devices", api.devices_json(self.devices, False).decode()))

    # -- requests -----------------------------------------------------------------------

    def _handle(self, _server, msg: Soup.ServerMessage, path: str, query, *_rest) -> None:
        headers: dict[str, str] = {}
        msg.get_request_headers().foreach(lambda name, value: headers.setdefault(name.lower(), value))
        out = msg.get_response_headers()
        for name, value in SECURITY_HEADERS.items():
            out.replace(name, value)
        verdict = self.gate.check(msg.get_method(), path, headers)
        if verdict.status != 200:
            log.debug("refused %s %s: %s", msg.get_method(), path, verdict.reason)
            if verdict.status == 405:
                out.replace("Allow", "GET, HEAD")
            self._reply(msg, verdict.status, "text/plain; charset=utf-8",
                        {401: b"Open this page from Proccoli.\n",
                         403: b"Not allowed.\n", 405: b"Only reading.\n"}[verdict.status])
            return
        self.last_request = self.monotonic()     # only a request let in keeps the view running
        query = query or {}
        if path == "/":
            self._file(msg, "index.html")
        elif path.startswith("/static/"):
            self._file(msg, path[len("/static/"):])
        elif path == "/guide" or path.startswith("/guide/"):
            self._guide(msg, path)
        elif path == SESSION_PATH:
            out.replace("Set-Cookie", self.gate.start_session())
            self._reply(msg, 204)
        elif path == "/api/devices":
            self._json(msg, api.devices_json(self.devices, self.running))
        elif path == "/api/history":
            self._json(msg, self._history(query.get("range")))
        elif path == "/api/processes":
            self._json(msg, self._processes())
        elif path == "/api/live":
            self._stream(msg)
        else:
            self._reply(msg, 404, "text/plain; charset=utf-8", b"Not found.\n")

    def _reply(self, msg, status: int, content_type: str = "", body: bytes = b"") -> None:
        msg.set_status(status, None)
        if content_type:
            msg.set_response(content_type, Soup.MemoryUse.COPY, body)

    def _json(self, msg, body: bytes) -> None:
        self._reply(msg, 200, "application/json", body)

    def _file(self, msg, name: str) -> None:
        path = self.files.get(name)           # only the page's own files, by name
        if path is None:
            self._reply(msg, 404, "text/plain; charset=utf-8", b"Not found.\n")
            return
        kind = TYPES.get(path.suffix) or mimetypes.guess_type(path.name)[0] or "text/plain"
        self._reply(msg, 200, kind, path.read_bytes())

    def _guide(self, msg, path: str) -> None:
        if path == "/guide":
            msg.get_response_headers().replace("Location", "/guide/")
            self._reply(msg, 301)
            return
        answer = self.guide.answer(path) if self.guide is not None else None
        if answer is None:
            body = b"Not found.\n" if self.guide is not None else \
                b"The user guide isn't installed.\n"
            self._reply(msg, 404, "text/plain; charset=utf-8", body)
            return
        self._reply(msg, 200, answer.content_type, answer.body)

    def _history(self, range_name: Optional[str]) -> bytes:
        # Opened for each request and closed after: a page asks now and
        # then, and a connection kept open would read an old snapshot.
        db = None
        try:
            db = self.history()
            return api.history_json(db, self.now_ms(), api.range_seconds(range_name))
        except Exception as exc:  # noqa: BLE001 - a broken history still shows live readings
            log.warning("can't read the history: %s", exc)
            return api.history_json(None, self.now_ms(), api.range_seconds(range_name))
        finally:
            if db is not None:
                db.close()

    def _processes(self) -> bytes:
        if self.processes is None:
            return api.processes_json((), {})
        now = self.monotonic()
        self._processes_asked = now
        if not self._processes_held:
            self.processes.acquire()
            self._processes_held = True
            self._processes_read = 0.0
        if now - self._processes_read >= self.process_interval_s:
            self.processes.refresh(now)
            self._processes_read = now
        return api.processes_json(self.processes.processes.values(), self._gpu_use())

    def _gpu_use(self) -> dict:
        if not self._last_payload:
            return {}
        from ..protocol.reader import gpu_use
        try:
            return gpu_use(json.loads(self._last_payload))
        except ValueError:
            return {}

    def _release_processes(self) -> None:
        if self._processes_held:
            self.processes.release()
            self._processes_held = False

    # -- the live stream ----------------------------------------------------------------

    def _stream(self, msg: Soup.ServerMessage) -> None:
        msg.set_status(200, None)
        headers = msg.get_response_headers()
        headers.set_encoding(Soup.Encoding.CHUNKED)
        headers.set_content_type("text/event-stream", None)
        self.streams.append(msg)
        msg.connect("finished", self._stream_closed)
        first = f"retry: {RETRY_MS}\n\n".encode() + api.event(
            "devices", api.devices_json(self.devices, self.running).decode())
        self._append(msg, first)

    def _stream_closed(self, msg) -> None:
        if msg in self.streams:
            self.streams.remove(msg)
        self.last_request = self.monotonic()

    def _send(self, data: bytes) -> None:
        for msg in list(self.streams):
            self._append(msg, data)

    @staticmethod
    def _append(msg, data: bytes) -> None:
        msg.get_response_body().append_bytes(GLib.Bytes.new(data))
        msg.unpause()

    def _housekeeping(self) -> bool:
        self._send(b": still here\n\n")
        now = self.monotonic()
        if self._processes_held and now - self._processes_asked > PROCESSES_KEPT_S:
            self._release_processes()           # nothing kept that isn't shown
        if (self.idle_s is not None and not self.streams
                and now - self.last_request > self.idle_s):
            self.on_idle()
        return True

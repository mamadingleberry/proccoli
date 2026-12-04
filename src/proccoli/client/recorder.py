"""One client of the running recorder, for every reader.

``RecorderClient`` finds the recorder (and follows it stopping and
starting again), asks for its devices (``Describe``), listens
(``Listen``), and hands its reader each documented message
(``protocol``): ``readings``, ``device-added``, ``device-removed``. A
recorder older than the protocol (``Describe`` is an unknown method)
can't be read: the reader is told it's ``UNREADABLE``, so it can say to
update Proccoli. How it reaches the recorder is the transport's
business (``transports``).
"""

from __future__ import annotations

import json
import logging
from typing import Callable, Optional

from ..protocol import messages, reader
from .transports import UNKNOWN_METHOD, CallFailed, Transport

log = logging.getLogger(__name__)

# Why ``on_status`` was called.
RECEIVING = "receiving"         # listening: messages come as they're sent
GONE = "gone"                   # no recorder (at start, or it stopped)
NO_ANSWER = "no-answer"         # it's there but didn't answer (the detail says why)
UNREADABLE = "unreadable"       # it speaks another protocol, or none (it's older)
NO_BUS = "no-bus"               # the transport couldn't open (the detail says why)


class RecorderClient:
    """Callbacks:

    - ``on_devices(devices)``: the recorder appeared; its devices in the
      documented form (each with Proccoli's own ``x-proccoli`` field);
    - ``on_message(message, text)``: a ``readings``, ``device-added`` or
      ``device-removed`` message, with its JSON text (passed on unread
      by the browser view);
    - ``on_status(connected, reason, detail)``: ``reason`` is one of
      ``RECEIVING``, ``GONE``, ``NO_ANSWER``, ``UNREADABLE``, ``NO_BUS``.
    """

    def __init__(self, transport: Transport, *,
                 on_devices: Callable[[list], None] = lambda _d: None,
                 on_message: Callable[[dict, str], None] = lambda _m, _t: None,
                 on_status: Callable[[bool, str, str], None] = lambda _c, _r, _d: None
                 ) -> None:
        self.transport = transport
        self.on_devices = on_devices
        self.on_message = on_message
        self.on_status = on_status
        self.connected = False
        self._refused: set = set()          # versions already said we can't read

    # -- lifecycle --------------------------------------------------------------------

    def start(self) -> None:
        self.transport.open(self._opened)

    def _opened(self, why: Optional[str]) -> None:
        if why is not None:
            self._status(False, NO_BUS, why)
            return
        self._follow()

    def _follow(self) -> None:
        t = self.transport
        t.listen("Message", self._message)
        t.watch(self._appeared, self._vanished)

    def stop(self) -> None:
        """Stop listening, and tell the recorder, so it stops sending."""
        t = self.transport
        t.unlisten()
        if self.connected and t.usable:
            t.call("Unsubscribe")
        t.unwatch()
        self.connected = False

    def reconnect(self) -> None:
        """Look for the recorder afresh (with ``auto_start``, the bus
        starts it)."""
        if not self.transport.usable:
            return
        self.transport.unwatch()
        self.transport.unlisten()
        self._follow()

    def call(self, method: str, args: Optional[tuple] = None, done=None,
             reply: Optional[str] = None) -> bool:
        """One of the recorder's own methods (``Retry``, ``Flush``); False,
        and nothing called, while it isn't connected."""
        if not self.connected or not self.transport.usable:
            return False
        self.transport.call(method, args, done, reply)
        return True

    # -- the recorder comes and goes --------------------------------------------------

    def _status(self, connected: bool, reason: str, detail: str = "") -> None:
        self.connected = connected
        self.on_status(connected, reason, detail)

    def _appeared(self) -> None:
        self.transport.call("Describe", done=self._described, reply="(s)")

    def _vanished(self) -> None:
        self._status(False, GONE)

    def _described(self, text: Optional[str], failed: Optional[CallFailed]) -> None:
        if failed is not None:
            if failed.name == UNKNOWN_METHOD:
                log.warning("the recorder is older than the readings protocol: "
                            "install both packages from the same release")
                self._status(False, UNREADABLE)
            else:
                self._status(False, NO_ANSWER, failed.message)
            return
        try:
            message = json.loads(text)
        except ValueError as exc:
            self._status(False, NO_ANSWER, str(exc))
            return
        if not self._accepts(message) or not isinstance(message.get("devices"), list):
            self._status(False, UNREADABLE)
            return
        self.on_devices([d for d in message["devices"] if isinstance(d, dict) and d.get("id")])
        self.transport.call("Listen", done=self._listening)

    def _listening(self, _answer, failed: Optional[CallFailed]) -> None:
        if failed is not None:
            self._status(False, NO_ANSWER, failed.message)
            return
        self._status(True, RECEIVING)

    # -- messages -----------------------------------------------------------------------

    def _accepts(self, message) -> bool:
        """Whether this reader reads ``message``; another version is
        logged once and ignored."""
        if reader.accepts(message):
            return True
        version = str(message.get("protocol")) if isinstance(message, dict) else "?"
        if version not in self._refused:
            self._refused.add(version)
            log.warning("the recorder speaks protocol %s; this reader understands %s.x",
                        version, messages.VERSION[0])
        return False

    def _message(self, text: str) -> None:
        try:
            message = json.loads(text)
        except ValueError:
            return
        if self._accepts(message) and _complete(message):
            self.on_message(message, text)


def _complete(message: dict) -> bool:
    """Whether a message has what its type needs (an unknown type is
    passed on: a newer minor version may add one)."""
    kind = message["type"]
    if kind == "device-added":
        device = message.get("device")
        return isinstance(device, dict) and bool(device.get("id"))
    if kind == "device-removed":
        return isinstance(message.get("id"), str) and bool(message["id"])
    return True

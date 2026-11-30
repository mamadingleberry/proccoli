"""How a reader reaches the recorder.

``RecorderClient`` needs five things of a way to the recorder: to open
it, to know when the recorder appears and goes, to hear its signals, to
call its methods, and to say whether it's still usable. ``Transport``
names them; ``DBusTransport`` does them on the session bus (a person's
recorder) or the system bus (the machine's). A transport that reads the
messages from a stream instead (another machine's ``--watch --json``
over SSH) implements the same five.

Every call is asynchronous and never starts the recorder: only the name
watcher asks the bus to, and only with ``auto_start``, so a reader that
closes after the recorder stopped can't launch one.
"""

from __future__ import annotations

import logging
from typing import Any, Callable, NamedTuple, Optional

from gi.repository import Gio, GLib

from ..metrics_bus import BUS_NAME, INTERFACE, OBJECT_PATH

log = logging.getLogger(__name__)

TIMEOUT_MS = 10_000
NO_START = Gio.DBusCallFlags.NO_AUTO_START
UNKNOWN_METHOD = "org.freedesktop.DBus.Error.UnknownMethod"


class CallFailed(NamedTuple):
    """Why a call failed: the remote error's name (``UNKNOWN_METHOD`` for
    a recorder that doesn't have the method), or "" when it never got an
    answer, and the message."""
    name: str
    message: str


# done(answer, None) on success; done(None, CallFailed) otherwise.
Done = Callable[[Any, Optional[CallFailed]], None]


class Transport:
    """A way to the recorder; see the module's docstring."""

    def open(self, ready: Callable[[Optional[str]], None]) -> None:
        """Get ready, then ``ready(None)``, or ``ready(why)`` if it can't."""
        raise NotImplementedError

    def watch(self, appeared: Callable[[], None], vanished: Callable[[], None]) -> None:
        """Call ``appeared`` when the recorder is there (at once if it
        is), ``vanished`` when it isn't (at once if it isn't)."""
        raise NotImplementedError

    def unwatch(self) -> None:
        raise NotImplementedError

    def listen(self, signal: str, handler: Callable[..., None]) -> None:
        """Call ``handler(*arguments)`` on each of the recorder's
        ``signal``."""
        raise NotImplementedError

    def unlisten(self) -> None:
        """Stop every ``listen``."""
        raise NotImplementedError

    def call(self, method: str, args: Optional[tuple] = None, done: Optional[Done] = None,
             reply: Optional[str] = None) -> None:
        """Call ``method`` with ``args`` (``(signature, values)``); ``done``
        gets the answer's first value (with ``reply``, its signature), or
        None for a method that answers nothing."""
        raise NotImplementedError

    @property
    def usable(self) -> bool:
        raise NotImplementedError


class DBusTransport(Transport):
    """The recorder's D-Bus interface, on ``connection`` (tests: a private
    bus), or on the session or system bus (``bus``), got when opened."""

    def __init__(self, connection: Optional[Gio.DBusConnection] = None, *,
                 bus: Gio.BusType = Gio.BusType.SESSION, auto_start: bool = False) -> None:
        self.connection = connection
        self.bus = bus
        self.auto_start = auto_start
        self._watch = 0
        self._signals: list[int] = []

    def open(self, ready: Callable[[Optional[str]], None]) -> None:
        if self.connection is not None:
            ready(None)
            return

        def got(_source, result) -> None:
            try:
                self.connection = Gio.bus_get_finish(result)
            except GLib.Error as exc:
                ready(exc.message)
                return
            ready(None)

        Gio.bus_get(self.bus, None, got)

    def watch(self, appeared: Callable[[], None], vanished: Callable[[], None]) -> None:
        self.unwatch()
        flags = (Gio.BusNameWatcherFlags.AUTO_START if self.auto_start
                 else Gio.BusNameWatcherFlags.NONE)
        self._watch = Gio.bus_watch_name_on_connection(
            self.connection, BUS_NAME, flags, lambda *_: appeared(), lambda *_: vanished())

    def unwatch(self) -> None:
        if self._watch:
            Gio.bus_unwatch_name(self._watch)
            self._watch = 0

    def listen(self, signal: str, handler: Callable[..., None]) -> None:
        self._signals.append(self.connection.signal_subscribe(
            BUS_NAME, INTERFACE, signal, OBJECT_PATH, None, Gio.DBusSignalFlags.NONE,
            lambda _c, _s, _p, _i, _n, params: handler(*params.unpack())))

    def unlisten(self) -> None:
        if self.connection is not None:
            for sid in self._signals:
                self.connection.signal_unsubscribe(sid)
        self._signals.clear()

    def call(self, method: str, args: Optional[tuple] = None, done: Optional[Done] = None,
             reply: Optional[str] = None) -> None:
        params = GLib.Variant(*args) if args is not None else None
        self.connection.call(BUS_NAME, OBJECT_PATH, INTERFACE, method, params,
                             GLib.VariantType.new(reply) if reply else None, NO_START,
                             TIMEOUT_MS, None, _finish(done, lambda c, r: c.call_finish(r)))

    def call_with_fd(self, method: str, args: tuple, fd: int, done: Optional[Done] = None,
                     reply: Optional[str] = None) -> None:
        """``call``, handing the recorder a copy of the open file ``fd``
        (the caller keeps and closes its own). D-Bus only."""
        fds = Gio.UnixFDList.new()
        fds.append(fd)
        self.connection.call_with_unix_fd_list(
            BUS_NAME, OBJECT_PATH, INTERFACE, method, GLib.Variant(*args),
            GLib.VariantType.new(reply) if reply else None, NO_START, TIMEOUT_MS, fds, None,
            _finish(done, lambda c, r: c.call_with_unix_fd_list_finish(r)[0]))

    @property
    def usable(self) -> bool:
        return self.connection is not None and not self.connection.is_closed()


def _finish(done: Optional[Done], finish: Callable) -> Optional[Callable]:
    """The Gio callback that hands ``done`` the answer or why it failed."""
    if done is None:
        return None

    def callback(conn, result) -> None:
        try:
            answer = finish(conn, result)
        except GLib.Error as exc:
            done(None, CallFailed(Gio.DBusError.get_remote_error(exc) or "", exc.message))
            return
        values = answer.unpack() if answer is not None else ()
        done(values[0] if values else None, None)

    return callback

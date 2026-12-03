"""The terminal side of ``proccoli --watch``: the curses ``Terminal`` and
``WatchApp``, the main loop that ties the recorder's readings, the
process table and the logs to the screen.

``WatchApp`` takes everything it touches (the terminal, the client, the
process monitor, the log follower, timers), so tests drive a whole
session with a ``FakeTerminal`` and no curses.

No work for what isn't on screen: the process table is read only while
the Processes tab shows; readings and log lines (the log files', and
systemd's about the recorder) are always kept, but drawn only on their
own tab.
"""

from __future__ import annotations

import logging
import signal
import time
from typing import Callable, Optional

from .render import render
from .state import ProcessRow, WatchState

log = logging.getLogger(__name__)

LOG_POLL_MS = 1000

# No colors: each style is a plain attribute, the same on every terminal
# (and on the Linux console).
STYLES = {
    "normal": None,
    "dim": "A_DIM",
    "bold": "A_BOLD",
    "tab": None,
    "tab-active": "A_REVERSE",
    "header": "A_UNDERLINE",
}


def key_name(code, curses) -> Optional[str]:
    """A key from ``get_wch()`` (a character or a curses key code) as
    ``WatchState.handle_key`` names it; None for keys it doesn't use."""
    if isinstance(code, str):
        return {"\t": "tab", "\n": "enter", "\r": "enter", "\x1b": "esc",
                "\x7f": "backspace", "\x08": "backspace", "\x03": "ctrl-c"}.get(code, code)
    names = {
        curses.KEY_UP: "up", curses.KEY_DOWN: "down", curses.KEY_PPAGE: "pgup",
        curses.KEY_NPAGE: "pgdn", curses.KEY_HOME: "home", curses.KEY_END: "end",
        curses.KEY_BTAB: "btab", curses.KEY_BACKSPACE: "backspace",
        curses.KEY_ENTER: "enter", curses.KEY_RESIZE: "resize",
    }
    return names.get(code)


def attributes(curses) -> dict:
    """Each style's curses attribute (0: none)."""
    return {name: getattr(curses, attr, 0) if attr else 0 for name, attr in STYLES.items()}


class Terminal:
    """The curses screen: ``size()``, ``draw(lines)``, ``keys()``, and
    ``on_input`` / ``on_resize`` to be called back from the main loop."""

    def __init__(self, screen, curses, *, io_add_watch=None, signal_add=None) -> None:
        from gi.repository import GLib
        self.screen = screen
        self.curses = curses
        self.io_add_watch = io_add_watch or (lambda fd, cb: GLib.unix_fd_add_full(
            GLib.PRIORITY_DEFAULT, fd, GLib.IOCondition.IN, lambda *_a: cb() or True))
        self.signal_add = signal_add or (lambda sig, cb: GLib.unix_signal_add(
            GLib.PRIORITY_DEFAULT, sig, lambda: cb() or True))
        curses.curs_set(0)
        screen.nodelay(True)
        screen.keypad(True)
        self.attrs = attributes(curses)

    def size(self) -> tuple[int, int]:
        height, width = self.screen.getmaxyx()
        return width, height

    def draw(self, lines) -> None:
        self.screen.erase()
        width, height = self.size()
        for y, line in enumerate(lines[:height]):
            x = 0
            for text, style in line:
                # The bottom-right cell can't be written without an error.
                room = width - x - (1 if y == height - 1 else 0)
                if room <= 0:
                    break
                try:
                    self.screen.addstr(y, x, text[:room], self.attrs.get(style, 0))
                except self.curses.error:
                    pass
                x += len(text[:room])
        self.screen.refresh()

    def keys(self) -> list[str]:
        out = []
        while True:
            try:
                code = self.screen.get_wch()
            except self.curses.error:
                return out
            name = key_name(code, self.curses)
            if name is not None:
                out.append(name)

    def on_input(self, callback: Callable[[], None]) -> None:
        self.io_add_watch(0, callback)

    def on_resize(self, callback: Callable[[], None]) -> None:
        def resized() -> None:
            import shutil
            size = shutil.get_terminal_size()
            self.curses.resizeterm(size.lines, size.columns)
            callback()
        self.signal_add(signal.SIGWINCH, resized)


class WatchApp:
    def __init__(self, state: WatchState, terminal, *, client=None, monitor=None,
                 follower=None, journal=None, interval_ms: int = 1000, timeout_add=None,
                 source_remove=None, quit: Callable[[], None] = lambda: None,
                 clock: Callable[[], float] = time.monotonic) -> None:
        from gi.repository import GLib
        self.state = state
        self.terminal = terminal
        self.client = client
        self.monitor = monitor
        self.follower = follower
        self.journal = journal
        self.interval_ms = interval_ms
        self.timeout_add = timeout_add or GLib.timeout_add
        self.source_remove = source_remove or GLib.source_remove
        self.quit = quit
        self.clock = clock
        self._process_timer = 0
        self._log_timer = 0
        self.frames = 0

    def start(self) -> None:
        if self.client is not None:
            c = self.client
            c.on_devices = lambda d: self._changed(self.state.set_devices, d, tab="overview")
            c.on_readings = lambda _t, r: self._changed(self.state.set_readings, r,
                                                        tab="overview")
            c.on_added = lambda d: self._changed(self.state.add_device, d, tab="overview")
            c.on_removed = lambda i: self._changed(self.state.remove_device, i, tab="overview")
            c.on_gone = lambda: self._changed(self.state.recorder_gone, tab="overview")
            c.start()
        if self.follower is not None:
            self.follower.start()
            self._log_timer = self.timeout_add(LOG_POLL_MS, self._poll_logs)
        if self.journal is not None:
            self.state.journal = self.journal.available
            self.journal.start(lambda lines: self._changed(self.state.add_log_lines, lines,
                                                           tab="logs"))
        self.terminal.on_input(self._input)
        self.terminal.on_resize(self.draw)
        self.draw()

    def stop(self) -> None:
        self._stop_processes()
        if self._log_timer:
            self.source_remove(self._log_timer)
            self._log_timer = 0
        if self.follower is not None:
            self.follower.stop()
        if self.journal is not None:
            self.journal.stop()
        if self.client is not None:
            self.client.stop()

    def draw(self) -> None:
        width, height = self.terminal.size()
        self.terminal.draw(render(self.state, width, height))
        self.frames += 1

    def _changed(self, update, *args, tab: str) -> None:
        update(*args)
        if self.state.tab == tab:
            self.draw()

    # -- keys ---------------------------------------------------------------------------

    def _input(self) -> None:
        for key in self.terminal.keys():
            if key == "resize":
                continue
            if not self.state.handle_key(key):
                self.quit()
                return
        self._follow_tab()
        self.draw()

    def _follow_tab(self) -> None:
        if self.state.tab == "processes":
            self._start_processes()
        else:
            self._stop_processes()

    # -- processes ----------------------------------------------------------------------

    def _start_processes(self) -> None:
        if self._process_timer or self.monitor is None:
            return
        self.monitor.acquire()
        self._read_processes()
        self._process_timer = self.timeout_add(self.interval_ms, self._tick)

    def _stop_processes(self) -> None:
        if self._process_timer:
            self.source_remove(self._process_timer)
            self._process_timer = 0
            self.monitor.release()          # which lets go of its table
            self.state.set_processes(())    # nothing kept that isn't shown

    def _tick(self) -> bool:
        self._read_processes()
        self.draw()
        return True

    def _read_processes(self) -> None:
        self.monitor.refresh(self.clock())
        gpu = getattr(self.client, "gpu_use", {}) or {}
        self.state.set_processes(ProcessRow.from_info(p, gpu)
                                 for p in self.monitor.processes.values())

    # -- logs ---------------------------------------------------------------------------

    def _poll_logs(self) -> bool:
        lines = self.follower.poll()
        if lines:
            self._changed(self.state.add_log_lines, lines, tab="logs")
        return True


def log_files(env=None) -> dict:
    """Each program's log file: the recorder's and the window's."""
    import os
    from .. import COLLECTOR, WINDOW
    from ..core.applog import log_path
    window = log_path(env if env is not None else os.environ)
    return {COLLECTOR: window.with_name(f"{COLLECTOR}.log"), WINDOW: window}


def run_watch(log_lines: int, env=None) -> int:
    """The full-screen view, until q or Ctrl+C. Logging to the terminal
    stops while it's up: lines would break the screen (they're in the
    log files, which the Logs tab shows)."""
    import curses
    import locale
    import os

    from gi.repository import GLib

    from ..core.system import System
    from mamadingleberry_app.core.sysroot import SysRoot
    from mamadingleberry_app.core.ticker import update_interval_ms
    from ..metrics import metrics_settings
    from ..processes.monitor import ProcessMonitor
    from .client import WatchClient
    from .journal import JournalFollower
    from .logs import LogFollower

    env = os.environ if env is None else env
    locale.setlocale(locale.LC_ALL, "")
    settings = metrics_settings()
    from ..metrics_bus import recorder_connection
    connection = recorder_connection()
    loop = GLib.MainLoop()

    def session(screen) -> None:
        terminal = Terminal(screen, curses)
        app = WatchApp(WatchState(log_lines), terminal,
                       client=WatchClient(connection),
                       monitor=ProcessMonitor(SysRoot("/"), settings, System()),
                       follower=LogFollower(log_files(env)),
                       journal=JournalFollower(System()),
                       interval_ms=update_interval_ms(settings), quit=loop.quit)
        for sig in (signal.SIGINT, signal.SIGTERM):
            GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, lambda: loop.quit() or False)
        app.start()
        try:
            loop.run()
        finally:
            app.stop()

    logging.disable(logging.CRITICAL)
    try:
        curses.wrapper(session)
    finally:
        logging.disable(logging.NOTSET)
    return 0

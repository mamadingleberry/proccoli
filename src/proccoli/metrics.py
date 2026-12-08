"""``proccoli``: record the history in the background.

A process without a window, started by the user's systemd
(``proccoli.service``): it reads every device at the *Update
Interval* and writes the history database, holding ``history.lock`` so it
is the only writer (the window reads, and takes over when it stops). It
follows the saved preferences live (dconf tells it of changes), never
asks for a password, and never imports Gtk.

    proccoli            (what the unit runs)
    proccoli --system   the machine recorder (proccoli-system.service):
                     settings from /etc/proccoli/recorder.conf, the history
                     in /var/lib/proccoli, readings on the system bus
    proccoli --once read every device once, print it, write nothing
    proccoli --status who's recording, since when, and the database
    proccoli --watch the readings, processes and logs in the terminal
                     (a line per update with --plain, or into a pipe)
    proccoli --version

Everything that touches the system is injected (``run(..., context=,
loop=, signals=)``), so tests drive it without a display or a real clock.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sqlite3
import signal
import sys
import time
from pathlib import Path
from typing import Callable, Mapping, Optional, Sequence

from . import COLLECTOR, WINDOW, __version__
from .watch.state import DEFAULT_LOG_LINES, MAX_LOG_LINES, MIN_LOG_LINES
from .web.access import DEFAULT_PORT

log = logging.getLogger("proccoli.metrics")

PROGRAM = COLLECTOR
# The exit status of a recorder that left because another one already
# serves the readings. The systemd unit counts it as success and doesn't
# restart on it, so a unit started beside a stray recorder doesn't loop.
EXIT_SUPERSEDED = 3
LOG_NAME = f"{COLLECTOR}.log"


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def build_parser() -> argparse.ArgumentParser:
    """The recorder's options (also its man page's)."""
    parser = argparse.ArgumentParser(
        prog=PROGRAM, description="Record Proccoli's history in the background.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--once", action="store_true",
                      help="read every device once, print it, and write nothing")
    what.add_argument("--status", action="store_true",
                      help="say who's recording, since when, and how big the history is")
    what.add_argument("--watch", action="store_true",
                      help="show the readings, processes and logs in the terminal (q quits)")
    what.add_argument("--web", action="store_true",
                      help="show the readings in a browser on this computer "
                           "(serves 127.0.0.1 only; Ctrl+C stops)")
    what.add_argument("--url", action="store_true",
                      help="start the browser view and print its address")
    what.add_argument("--start-at-boot", action="store_true",
                      help="record from boot, not only while you're logged in "
                           "(turns on lingering for your account)")
    what.add_argument("--no-start-at-boot", action="store_true",
                      help="record only while you're logged in")
    parser.add_argument("--system", action="store_true",
                        help="record for the whole machine (the system unit runs this): "
                             "settings from /etc/proccoli/recorder.conf, the history in "
                             "/var/lib/proccoli, readings on the system bus")
    parser.add_argument("--plain", action="store_true",
                        help="with --watch: print a line per update instead "
                             "(also when the output isn't a terminal)")
    parser.add_argument("--log-lines", type=log_lines, default=DEFAULT_LOG_LINES, metavar="N",
                        help=f"with --watch: keep the last N log lines (default "
                             f"{DEFAULT_LOG_LINES}, {MIN_LOG_LINES} to {MAX_LOG_LINES})")
    parser.add_argument("--port", type=port_number, default=None, metavar="N",
                        help=f"with --web or --url: the port on 127.0.0.1 "
                             f"(default {DEFAULT_PORT})")
    parser.add_argument("--debug", action="store_true", help="log debugging to stderr")
    return parser


def port_number(text: str) -> int:
    """``--port``: a port a user may listen on."""
    try:
        n = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a whole number: {text!r}") from None
    if not 1024 <= n <= 65535:
        raise argparse.ArgumentTypeError(f"between 1024 and 65535, not {n}")
    return n


def log_lines(text: str) -> int:
    """``--log-lines``: a whole number in range."""
    try:
        n = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a whole number: {text!r}") from None
    if not MIN_LOG_LINES <= n <= MAX_LOG_LINES:
        raise argparse.ArgumentTypeError(
            f"between {MIN_LOG_LINES} and {MAX_LOG_LINES}, not {n}")
    return n


def watch_mode(args, stdin=None, stdout=None) -> str:
    """"screen" for the full-screen view, "plain" for a line per update:
    with ``--plain``, or when either end isn't a terminal."""
    stdin, stdout = stdin or sys.stdin, stdout or sys.stdout
    if args.plain or not (stdin.isatty() and stdout.isatty()):
        return "plain"
    return "screen"


def metrics_settings(settings=None):
    """The user's real settings (dconf) under ``Profile.metrics()``."""
    from .core.profile import Profile, profile_settings
    from .core.settings import Settings
    return profile_settings(settings or Settings.load(), Profile.metrics())


def machine_settings(sysroot, settings=None):
    """The machine recorder's settings: ``/etc/proccoli/recorder.conf``
    pinned over in-memory defaults (it isn't anyone's session, so no
    dconf), under ``Profile.metrics()``."""
    from .core.machine_config import machine_profile, read_machine_config
    from .core.profile import Profile, profile_settings
    from .core.settings import Settings
    profile = machine_profile(Profile.metrics(), read_machine_config(sysroot))
    return profile_settings(settings or Settings.in_memory(), profile)


# -- --once ---------------------------------------------------------------------------


def read_once(context, sleep: Callable[[float], None] = time.sleep,
              clock: Callable[[], float] = time.monotonic) -> dict:
    """Every device's readings: two samples an update interval apart (rates
    need two). ``{device id: {"name", "readings": {name: [value, unit]}}}``."""
    from mamadingleberry_app.core.ticker import update_interval_ms
    devices = context.devices
    devices.start()                       # discover, without the ticker
    devices.refresh(clock())
    sleep(update_interval_ms(context.settings) / 1000)
    devices.refresh(clock())
    out = {}
    for monitor in devices.monitors():
        snap = monitor.latest
        if snap is None:
            continue
        units = snap.stats_units()
        out[monitor.info.id] = {
            "name": monitor.info.name,
            "readings": {k: [v, units.get(k, "")] for k, v in snap.stats_values().items()
                         if v is not None}}
    return out


# -- --status ---------------------------------------------------------------------------


def status_path(args, env: Mapping[str, str], home: Optional[Path] = None) -> Path:
    """The history ``--status`` reports on: with ``--system``, the
    machine recorder's."""
    if args.system:
        from .core.machine_config import machine_history_path
        return machine_history_path(env)
    from .core.history_store import history_path
    return history_path(env, home)


def status(history_path: Path, system, now_s: Optional[float] = None) -> tuple[int, str]:
    """``(exit code, text)``: 0 when something is recording."""
    from .core.history_db import HistoryDb, files_size
    from .core.history_lock import HistoryLock, lock_path
    from mamadingleberry_app.core.units import iso_utc
    now_s = time.time() if now_s is None else now_s
    lock = HistoryLock(system, lock_path(history_path))
    recording = not lock.acquire()
    lock.release()
    lines = [f"History: {history_path}"]
    if not history_path.exists():
        lines.append("Nothing recorded yet.")
        return (0 if recording else 1), "\n".join(lines)
    try:
        db = HistoryDb(history_path, readonly=True)
    except (OSError, sqlite3.Error):
        # The machine's history is readable by the proccoli group only.
        lines.append("Can't read it: only root and members of the proccoli group can.")
        return 1, "\n".join(lines)
    try:
        writer = json.loads(db.meta("writer") or "null")
        sessions = db.sessions()
        oldest = min((s for s, _ in sessions), default=None)
    finally:
        db.close()
    if recording and writer:
        lines.append(f"Recording: by {writer.get('program', '?')} {writer.get('version', '')} "
                     f"(process {writer.get('pid', '?')}) since "
                     f"{iso_utc(writer.get('since', 0) / 1000)}")
    elif recording:
        lines.append("Recording.")
    else:
        lines.append("Not recording: neither proccoli nor the window is running.")
    from mamadingleberry_app.core.units import Base, format_bytes
    lines.append(f"Size on disk: {format_bytes(files_size(history_path), Base.BINARY)}")
    if oldest is not None:
        lines.append(f"Oldest recording: {iso_utc(oldest / 1000)}")
    from .core.background import linger_on
    if linger_on(system) is False:
        lines.append(f"Not recording before you log in: `{PROGRAM} --start-at-boot` "
                     "records from boot.")
    day_ago = (now_s - 86400) * 1000
    lines.append(f"Runs in the last day: {sum(1 for _, end in sessions if end >= day_ago)}")
    return (0 if recording else 1), "\n".join(lines)


# -- running ------------------------------------------------------------------------------


class Collector:
    """The running collector: the devices, the history store and the loop.
    ``start`` begins recording, ``stop`` writes everything out."""

    def __init__(self, context, history_path: Path, *, wall_clock=time.time,
                 idle=None, bus=None, import_dir=None,
                 on_superseded: Optional[Callable[[Optional[int]], None]] = None,
                 machine: bool = False, watch_machine=None,
                 machine_history: Optional[Path] = None) -> None:
        """``bus``: a ``Gio.DBusConnection`` to serve readings on (tests);
        None: the session bus (the system bus when ``machine``); False:
        don't serve. ``import_dir``: the old per-day statistics files,
        imported once by the writer. ``on_superseded(pid)``: another
        recorder already serves the readings. ``machine``: this is the
        machine recorder. ``watch_machine(appeared)``: watches for the
        machine recorder and returns a function that stops watching
        (``metrics_service.watch_machine_recorder``; a person's recorder
        stands down when it appears, if this person may read the machine
        recorder's history, ``machine_history``: the proccoli group)."""
        from .core.history_lock import HistoryLock, lock_path
        from .core.history_store import HistoryStore
        self.context = context
        self.lock = HistoryLock(context.system, lock_path(history_path))
        self.store = HistoryStore(context.devices, context.settings, history_path,
                                  __version__, wall_clock=wall_clock, idle=idle,
                                  lock=self.lock, program=PROGRAM, graphs=False,
                                  import_dir=import_dir, shared=machine)
        if context.device_keys is not None:      # devices' keys stay the same run to run
            context.device_keys.source = self.store.device_secret
        self.bus = bus
        self.on_superseded = on_superseded
        self.machine = machine
        self.watch_machine = watch_machine
        if machine_history is None:
            from .core.machine_config import machine_history_path
            machine_history = machine_history_path(os.environ)
        self.machine_history = machine_history
        self._unwatch: Optional[Callable[[], None]] = None
        self.service = None

    def start(self) -> None:
        self.context.start()
        devices = [m.info.id for m in self.context.devices.monitors()]
        log.info("%s %s started: %d devices (%s)", PROGRAM, __version__, len(devices),
                 ", ".join(devices))
        self.store.open()
        log.info("recording: %s", "writing the history" if self.store.writer
                 else "another process writes it; waiting to take over")
        if self.bus is not False:
            # Every reading, for the window.
            from gi.repository import Gio
            from .metrics_service import MetricsService
            self.service = MetricsService(self.context.devices, self.context.ticker,
                                          self.store, self.context.settings,
                                          on_superseded=self.on_superseded)
            self.service.start(self.bus, Gio.BusType.SYSTEM if self.machine
                               else Gio.BusType.SESSION)
        if not self.machine and self.watch_machine is not None:
            self._unwatch = self.watch_machine(self._machine_appeared)

    def _machine_appeared(self, pid: Optional[int]) -> None:
        """The machine recorder serves the readings: this person's isn't
        needed (their history stays, for the times before), unless they
        may not read the machine's (outside the proccoli group), when
        theirs is all they have."""
        if not self.context.system.readable(self.machine_history):
            log.info("the machine recorder (PID %s) started; this person can't read it, "
                     "so this recorder keeps recording",
                     pid if pid is not None else "unknown")
            return
        log.info("the machine recorder (PID %s) serves the readings",
                 pid if pid is not None else "unknown")
        if self.on_superseded is not None:
            self.on_superseded(pid)

    def stop(self) -> None:
        if self._unwatch is not None:
            self._unwatch()
            self._unwatch = None
        if self.service is not None:
            self.service.stop()
        self.store.shutdown()                 # commits, ends the session, frees the lock
        self.context.stop()
        log.info("%s stopped", PROGRAM)


def run(context=None, history_path: Optional[Path] = None, loop=None,
        signals: Optional[Callable] = None, runtime=None, bus=None,
        interactive: bool = False, machine: bool = False, watch_machine=None) -> int:
    """Record until SIGTERM or SIGINT (status 0), or until it turns out
    another recorder already serves the readings (one per user is all
    there's ever a use for, and none beside the machine recorder;
    ``EXIT_SUPERSEDED``). ``interactive``: started from a terminal, where a
    word about the window helps. ``machine``: the machine recorder.
    ``watch_machine``: as for ``Collector`` (default: the system bus).
    Everything is injectable."""
    from gi.repository import GLib
    from .context import build_metrics_context
    from .core.history_store import history_path as default_history_path, old_stats_dir
    if context is None:
        context = build_metrics_context(metrics_settings())
    if watch_machine is None and not machine and bus is None:
        from .metrics_service import watch_machine_recorder
        watch_machine = watch_machine_recorder
    collector = Collector(context, history_path or default_history_path(),
                          idle=GLib.idle_add, bus=bus,
                          import_dir=None if history_path or machine else old_stats_dir(),
                          machine=machine, watch_machine=watch_machine)
    loop = loop or GLib.MainLoop()
    left = []

    def superseded(_pid) -> None:
        log.info("leaving: another recorder serves the readings")
        left.append(True)
        if interactive:
            log.info("this program records in the background; the window is %s",
                     WINDOW)
        loop.quit()
    collector.on_superseded = superseded

    def quit_loop(*_a) -> bool:
        log.info("stopping on a signal")
        loop.quit()
        return False

    add_signal = signals or (lambda sig, cb: GLib.unix_signal_add(
        GLib.PRIORITY_DEFAULT, sig, cb))
    for sig in (signal.SIGTERM, signal.SIGINT):
        add_signal(sig, quit_loop)
    collector.start()
    try:
        loop.run()
    finally:
        collector.stop()
        if runtime is not None:
            runtime.shutdown()            # the log file, the watchdog, the hook
    return EXIT_SUPERSEDED if left else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    from mamadingleberry_app.core.runtime import console_logging
    console_logging(logging.DEBUG if args.debug else logging.INFO)
    if args.watch:
        # Before anything the recorder needs: --watch loads only what it shows.
        try:
            if watch_mode(args) == "screen":
                from .watch.terminal import run_watch
                return run_watch(args.log_lines)
            from .watch.client import print_updates
            print_updates(lambda line: print(line, flush=True))
            return 0
        except KeyboardInterrupt:
            return 0
    if args.web or args.url:
        # Like --watch: none of the recorder's own parts are loaded.
        port = args.port or DEFAULT_PORT
        if args.url:
            from .web.run import print_url
            return print_url(port)
        from .web.run import run_web
        return run_web(port, print_line=lambda line: print(line, flush=True))
    from .core.history_store import history_path
    from .core.system import System
    if args.status:
        code, text = status(status_path(args, os.environ), System())
        print(text)
        return code
    if args.start_at_boot or args.no_start_at_boot:
        from .core.background import start_at_boot
        ok, text = start_at_boot(System(), args.start_at_boot)
        print(text)
        return 0 if ok else 1
    from .context import build_metrics_context
    if args.system:
        from .core.machine_config import machine_history_path, machine_state_dir
        from mamadingleberry_app.core.sysroot import SysRoot
        context = build_metrics_context(machine_settings(SysRoot("/")))
    else:
        context = build_metrics_context(metrics_settings())
    if args.once:
        for device_id, info in read_once(context).items():
            print(f"{device_id} ({info['name']})")
            for name, (value, unit) in sorted(info["readings"].items()):
                print(f"  {name}: {value:g} {unit}".rstrip())
        context.stop()
        return 0
    from .core.logs import log_path, runtime as program_runtime
    if args.system:
        runtime = program_runtime(context.settings,
                                  machine_state_dir(os.environ) / LOG_NAME).start()
        return run(context, machine_history_path(os.environ), runtime=runtime,
                   interactive=sys.stderr.isatty(), machine=True)
    runtime = program_runtime(context.settings, log_path(COLLECTOR)).start()
    return run(context, runtime=runtime, interactive=sys.stderr.isatty())


if __name__ == "__main__":
    sys.exit(main())

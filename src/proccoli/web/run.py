"""``proccoli --web``: the program around the server.

Started by systemd (``proccoli-web.socket``) on the first request, it
serves the socket systemd hands it and leaves after a few minutes with
no page open, so it costs nothing while nobody looks. Started by hand,
it listens itself and runs until Ctrl+C. Either way it reads the
recorder's readings over D-Bus, the history read-only, and the
processes only while a page shows them.
"""

from __future__ import annotations

import logging
import os
import signal
import sys
from pathlib import Path
from typing import Callable, Mapping, Optional, TextIO

from .access import DEFAULT_PORT, page_url, read_or_create_token, token_path
from .opener import start_socket

log = logging.getLogger(__name__)

IDLE_S = 5 * 60              # socket-activated: leave after this long unused
SD_LISTEN_FDS_START = 3
NO_SOUP = ("The web view needs libsoup 3, which isn't installed "
           "(sudo apt install gir1.2-soup-3.0).")


def activated_fd(env: Mapping[str, str], pid: int) -> Optional[int]:
    """The listening socket systemd passed us, if it did."""
    if env.get("LISTEN_PID") != str(pid):
        return None
    try:
        count = int(env.get("LISTEN_FDS", "0"))
    except ValueError:
        return None
    return SD_LISTEN_FDS_START if count >= 1 else None


def history_opener(choice) -> Callable[[], object]:
    """Opens read-only the history of the recorder the page follows
    (``choice``, a ``RecorderChoice``), so its charts and its readings
    come from the same one; None while there's none yet."""
    from ..core.history_db import HistoryDb

    def open_history():
        if Path(choice.history).exists():
            return HistoryDb(choice.history, readonly=True)
        return None
    return open_history


def soup_available() -> bool:
    import gi
    try:
        gi.require_version("Soup", "3.0")
        from gi.repository import Soup  # noqa: F401
    except (ValueError, ImportError):
        return False
    return True


def show_url(port: int, system, env: Mapping[str, str] = os.environ) -> tuple[str, Optional[str]]:
    """``--url``: the page's address, with the token (made if needed),
    after starting the browser view so the address opens; and, when it
    couldn't be started, why and what to run instead (else None). Only
    the default port has a socket to start: another is served by
    ``--web --port``."""
    url = page_url(port, read_or_create_token(token_path(env)))
    if port != DEFAULT_PORT:
        return url, (f"The browser view starts by itself only on port {DEFAULT_PORT}. "
                     f"To open this address, run proccoli --web --port {port}.")
    why = start_socket(system)
    if why is not None:
        return url, f"{why} To open the address, run proccoli --web."
    return url, None


def print_url(port: int, system=None, env: Mapping[str, str] = os.environ,
              out: TextIO = sys.stdout, err: TextIO = sys.stderr) -> int:
    """``--url`` in a terminal: the address on ``out``, and why it won't
    open on ``err``; the exit code (1 when the view wasn't started)."""
    if system is None:
        from ..core.system import System
        system = System()
    url, why = show_url(port, system, env)
    print(url, file=out)
    if why is None:
        return 0
    print(why, file=err)
    return 1


def connect_recorder(server, choice=None):
    """Feed ``server`` the devices and readings of the recorder
    ``choice`` follows (None: ``default_recorder()``), as they come,
    unread; the started client, or None when its bus can't be reached
    (the history and processes still show, and the page says there's no
    recorder)."""
    from gi.repository import GLib

    from ..metrics_bus import recorder_connection
    from ..watch.client import WatchClient
    try:
        client = WatchClient(recorder_connection(choice), on_devices=server.set_devices,
                             on_raw=server.readings, on_added=server.device_added,
                             on_removed=server.device_removed, on_gone=server.recorder_gone)
    except GLib.Error as exc:
        log.warning("can't reach the recorder: %s", exc.message)
        server.recorder_gone()
        return None
    client.start()
    return client


def open_guide():
    """The installed user guide (or a checkout's), or None without one."""
    from .. import __version__
    from . import guide
    root = guide.find(guide.candidates(Path(__file__).resolve().parents[1]))
    if root is None:
        log.info("the user guide isn't installed")
        return None
    return guide.Guide(root, __version__)


def run_web(port: int = DEFAULT_PORT, env: Mapping[str, str] = os.environ,
            print_line: Callable[[str], None] = print) -> int:
    if not soup_available():
        print_line(NO_SOUP)
        return 1
    from gi.repository import Gio, GLib

    from mamadingleberry_app.core.sysroot import SysRoot
    from ..core.system import System
    from mamadingleberry_app.core.ticker import update_interval_ms
    from ..metrics import metrics_settings
    from ..processes.monitor import ProcessMonitor
    from .access import Gate
    from .server import WebServer

    loop = GLib.MainLoop()
    tokens = token_path(env)
    token = read_or_create_token(tokens)
    settings = metrics_settings()
    fd = activated_fd(env, os.getpid())
    server_port = port
    if fd is not None:
        sock = Gio.Socket.new_from_fd(fd)
        server_port = sock.get_local_address().get_port()
    from ..metrics_bus import default_recorder
    choice = default_recorder(env=env)
    server = WebServer(Gate(server_port, tokens), history=history_opener(choice), guide=open_guide(),
                       processes=ProcessMonitor(SysRoot("/"), settings, System()),
                       idle_s=IDLE_S if fd is not None else None, on_idle=loop.quit,
                       process_interval_s=update_interval_ms(settings) / 1000)
    try:
        if fd is not None:
            server.listen_socket(sock)
        else:
            server.listen(port)
    except GLib.Error as exc:
        print_line(f"Proccoli couldn't listen on 127.0.0.1:{port}: {exc.message}")
        return 1
    client = connect_recorder(server, choice)
    server.start()
    if fd is None:
        print_line(f"Open {page_url(server_port, token)} (Ctrl+C stops)")
    for sig in (signal.SIGINT, signal.SIGTERM):
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, lambda: loop.quit() or False)
    try:
        loop.run()
    finally:
        if client is not None:
            client.stop()
        server.stop()
    return 0

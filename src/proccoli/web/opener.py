"""Starting the browser view: the window's *Open in Browser* starts its
socket, then opens its address (with the sign-in token) in the default
browser; *Help* does the same for the user guide, which needs no sign-in
(``guide=True``); ``proccoli --url`` starts it the same way before
printing the address (``start_socket``).

Display-free: ``System`` runs ``systemctl`` and ``open_uri`` is the
window's launcher, so tests fake both.
"""

from __future__ import annotations

import os
from typing import Callable, Mapping, Optional

from .access import DEFAULT_PORT, page_url, read_or_create_token, token_path

SOCKET_UNIT = "proccoli-web.socket"
NO_SYSTEMCTL = "Proccoli couldn't start the browser view: systemctl isn't available."
NOT_STARTED = "Proccoli couldn't start the browser view."
START = ["systemctl", "--user", "start", SOCKET_UNIT]


def guide_url(port: int) -> str:
    """The user guide's address: no token, so none stays in the address bar."""
    return f"http://127.0.0.1:{port}/guide/"


def not_started(err: str) -> str:
    """Why the start failed, from ``systemctl``'s last line of errors."""
    detail = err.strip().splitlines()[-1] if err.strip() else ""
    return f"{NOT_STARTED} {detail}".strip()


def start_socket(system) -> Optional[str]:
    """Start the browser view's socket and wait for it (a terminal's
    ``--url``): None when it's listening, otherwise why not."""
    if system.which("systemctl") is None:
        return NO_SYSTEMCTL
    rc, _out, err = system.run(START)
    return not_started(err) if rc != 0 else None


class BrowserView:
    def __init__(self, system, open_uri: Callable[[str], None],
                 env: Mapping[str, str] = os.environ, port: int = DEFAULT_PORT) -> None:
        self.system = system
        self.open_uri = open_uri
        self.env = env
        self.port = port

    def url(self) -> str:
        return page_url(self.port, read_or_create_token(token_path(self.env)))

    def open(self, done: Callable[[Optional[str]], None], guide: bool = False) -> None:
        """Start the socket, then open the page (with ``guide``, the user
        guide); ``done(None)`` when it opened, ``done(message)`` with what
        went wrong otherwise."""
        if self.system.which("systemctl") is None:
            done(NO_SYSTEMCTL)
            return

        def started(rc: int, _out: str, err: str) -> None:
            if rc != 0:
                done(not_started(err))
                return
            try:
                url = guide_url(self.port) if guide else self.url()
            except OSError as exc:
                done(f"Proccoli couldn't make the browser view's sign-in: {exc.strerror}")
                return
            self.open_uri(url)
            done(None)
        self.system.run_async(START, started)

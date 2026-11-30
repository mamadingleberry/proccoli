"""The window's *Open in Browser*: start the browser view's socket, then
open its address (with the sign-in token) in the default browser.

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


class BrowserView:
    def __init__(self, system, open_uri: Callable[[str], None],
                 env: Mapping[str, str] = os.environ, port: int = DEFAULT_PORT) -> None:
        self.system = system
        self.open_uri = open_uri
        self.env = env
        self.port = port

    def url(self) -> str:
        return page_url(self.port, read_or_create_token(token_path(self.env)))

    def open(self, done: Callable[[Optional[str]], None]) -> None:
        """Start the socket, then open the page; ``done(None)`` when it
        opened, ``done(message)`` with what went wrong otherwise."""
        if self.system.which("systemctl") is None:
            done(NO_SYSTEMCTL)
            return

        def started(rc: int, _out: str, err: str) -> None:
            if rc != 0:
                detail = err.strip().splitlines()[-1] if err.strip() else ""
                done(f"{NOT_STARTED} {detail}".strip())
                return
            try:
                url = self.url()
            except OSError as exc:
                done(f"Proccoli couldn't make the browser view's sign-in: {exc.strerror}")
                return
            self.open_uri(url)
            done(None)
        self.system.run_async(["systemctl", "--user", "start", SOCKET_UNIT], started)

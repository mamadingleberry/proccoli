"""Who may ask the web view what.

A local port can be reached by every user of the computer and by any web
page open in a browser, so the readings are behind a token: a random
secret in a file only you can read. Its address carries it in the URL's
``#fragment``, which browsers never send to a server or in a
``Referer``; the page trades it for a cookie (``HttpOnly``,
``SameSite=Strict``) and wipes it from the address bar.

A token works once: signing in puts a new one in the file, so one caught
on its way to the browser (a command line, the browser's history) lets
nobody in. Browsers send a cookie for 127.0.0.1 to every port there,
another user's included, so the cookie is random, kept only in this
server's memory and good for ``SESSION_S``: one that leaks tells nothing
about the token or the next cookie, and dies with the server.

Every request is also checked for its ``Host`` (a page on another site
that renamed itself to 127.0.0.1, DNS rebinding, is refused), its
``Origin`` (only this page's own) and its method (only reading).
"""

from __future__ import annotations

import hmac
import os
import secrets
import time
from pathlib import Path
from typing import Callable, Mapping, NamedTuple, Optional

DEFAULT_PORT = 8737
HOSTS = ("127.0.0.1", "localhost")
COOKIE = "proccoli"
TOKEN_HEADER = "X-Proccoli-Token"
SESSION_PATH = "/api/session"
READ_METHODS = frozenset({"GET", "HEAD"})
TOKEN_MODE = 0o600
SESSION_S = 12 * 3600       # how long a signed-in page's cookie lets it read


def token_path(env: Mapping[str, str] = os.environ, home: Optional[Path] = None) -> Path:
    """``$XDG_STATE_HOME/proccoli/web-token``."""
    from ..core.history_store import state_dir
    return state_dir(env, home) / "web-token"


def read_or_create_token(path: Path) -> str:
    """The token in ``path``, made (readable only by you) when there's
    none, or when the file's empty. A file others can read is made
    private again: the token stays secret only while it is."""
    try:
        text = path.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        text = ""
    if text:
        if path.stat().st_mode & 0o077:
            path.chmod(TOKEN_MODE)
        return text
    return renew_token(path)


def read_token(path: Path) -> Optional[str]:
    """The token in ``path``; None when there's none (nothing is made)."""
    try:
        return path.read_text(encoding="ascii").strip() or None
    except (OSError, UnicodeDecodeError):
        return None


def renew_token(path: Path) -> str:
    """A new token in ``path``, readable only by you, in place of the old."""
    path.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(32)
    tmp = path.with_name(path.name + ".new")
    tmp.unlink(missing_ok=True)
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, TOKEN_MODE)
    with os.fdopen(fd, "w", encoding="ascii") as f:
        f.write(token + "\n")
    os.replace(tmp, path)
    return token


def page_url(port: int, token: str) -> str:
    """The address that opens the page and lets it in."""
    return f"http://127.0.0.1:{port}/#{token}"


def cookie_from_header(header: Optional[str]) -> Optional[str]:
    """Our cookie's value in a ``Cookie`` header, if it's there."""
    for part in (header or "").split(";"):
        name, sep, value = part.strip().partition("=")
        if sep and name == COOKIE:
            return value
    return None


class Verdict(NamedTuple):
    status: int        # 200: go ahead
    reason: str        # for the log; never carries the token


OK = Verdict(200, "")


class Gate:
    """Decides each request. The page and its files hold no readings, so
    they're open to any request that passes the ``Host``, ``Origin`` and
    method checks; ``/api/session`` wants the token, and the rest of
    ``/api/`` the cookie. ``token_file``: where the token is, read at
    each sign-in (the window writes it, and each sign-in replaces it)."""

    def __init__(self, port: int, token_file: Path, *,
                 monotonic: Callable[[], float] = time.monotonic) -> None:
        self.port = port
        self.token_file = token_file
        self.monotonic = monotonic
        self._sessions: dict[str, float] = {}     # cookie: when it stops working
        self.hosts = {f"{h}:{port}" for h in HOSTS}
        self.origins = {f"http://{h}" for h in self.hosts}

    def check(self, method: str, path: str, headers: Mapping[str, str]) -> Verdict:
        """``headers``: the request's, by lower-case name."""
        if method not in READ_METHODS:
            return Verdict(405, f"method {method}")
        if headers.get("host") not in self.hosts:
            return Verdict(403, "wrong Host")
        origin = headers.get("origin")
        if origin is not None and origin not in self.origins:
            return Verdict(403, "wrong Origin")
        if not path.startswith("/api/"):
            return OK
        if path == SESSION_PATH:
            if self.token_matches(headers.get(TOKEN_HEADER.lower())):
                return OK
            return Verdict(401, "no token")
        if self.cookie_matches(cookie_from_header(headers.get("cookie"))):
            return OK
        return Verdict(401, "no cookie")

    def token_matches(self, given: Optional[str]) -> bool:
        token = read_token(self.token_file)
        return (given is not None and token is not None
                and hmac.compare_digest(given.encode(), token.encode()))

    def cookie_matches(self, given: Optional[str]) -> bool:
        now = self.monotonic()
        for cookie, ends in list(self._sessions.items()):
            if ends <= now:
                del self._sessions[cookie]
        if given is None:
            return False
        found = False
        for cookie in self._sessions:         # every one compared: no early answer to time
            found |= hmac.compare_digest(given.encode(), cookie.encode())
        return found

    def start_session(self) -> str:
        """For a request the token let in: the token is used up (a new
        one goes in the file), and the page gets a cookie of its own; the
        ``Set-Cookie`` header ``/api/session`` answers with."""
        renew_token(self.token_file)
        cookie = secrets.token_urlsafe(32)
        self._sessions[cookie] = self.monotonic() + SESSION_S
        return f"{COOKIE}={cookie}; Path=/; Max-Age={SESSION_S}; HttpOnly; SameSite=Strict"

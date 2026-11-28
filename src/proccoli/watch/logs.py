"""Follows Proccoli's own log files for ``proccoli --watch``.

Each log is read from where it ended when ``--watch`` started, so only
new lines show. A log that rotates (renamed to ``.1``, a new file in its
place) is finished from the old file, then followed from the start of
the new one; a log that doesn't exist yet is waited for and read from
its first line. Each line comes back tagged with its program.

File access goes through ``opener(path) -> binary file`` and
``identity(path) -> (device, inode) or None``, so tests use files of
their own.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import BinaryIO, Callable, Optional

# The most read from one log in one poll, so a runaway log can't stall
# the screen; the rest is read on the next poll.
MAX_READ = 256 * 1024


def file_identity(path: Path) -> Optional[tuple[int, int]]:
    try:
        st = os.stat(path)
    except OSError:
        return None
    return st.st_dev, st.st_ino


def open_binary(path: Path) -> BinaryIO:
    return open(path, "rb")


class _Followed:
    def __init__(self, program: str, path: Path) -> None:
        self.program = program
        self.path = path
        self.file: Optional[BinaryIO] = None
        self.identity: Optional[tuple[int, int]] = None
        self.partial = b""


class LogFollower:
    def __init__(self, logs: dict[str, Path], *,
                 opener: Callable[[Path], BinaryIO] = open_binary,
                 identity: Callable[[Path], Optional[tuple[int, int]]] = file_identity) -> None:
        """``logs``: program name -> its log file."""
        self.opener = opener
        self.identity = identity
        self.logs = [_Followed(program, Path(path)) for program, path in logs.items()]

    def start(self) -> None:
        """Open each log that exists at its end."""
        for log in self.logs:
            if self._open(log):
                log.file.seek(0, os.SEEK_END)

    def stop(self) -> None:
        for log in self.logs:
            self._close(log)

    def poll(self) -> list[tuple[str, str]]:
        """The complete lines written since the last poll, as
        ``(program, line)``."""
        out: list[tuple[str, str]] = []
        for log in self.logs:
            if log.file is not None:
                out += self._read(log)
            now = self.identity(log.path)
            if now is not None and now != log.identity:
                # Rotated (or new): the old file is finished; on to the new one.
                if log.partial:
                    out.append((log.program, log.partial.decode("utf-8", "replace")))
                    log.partial = b""
                self._close(log)
                if self._open(log):
                    out += self._read(log)
        return out

    def _open(self, log: _Followed) -> bool:
        try:
            log.file = self.opener(log.path)
        except OSError:
            log.file, log.identity = None, None
            return False
        log.identity = self.identity(log.path)
        return True

    @staticmethod
    def _close(log: _Followed) -> None:
        if log.file is not None:
            log.file.close()
        log.file, log.identity = None, None

    @staticmethod
    def _read(log: _Followed) -> list[tuple[str, str]]:
        try:
            data = log.file.read(MAX_READ)
        except OSError:
            return []
        if not data:
            return []
        *lines, log.partial = (log.partial + data).split(b"\n")
        return [(log.program, line.decode("utf-8", "replace").rstrip("\r"))
                for line in lines]

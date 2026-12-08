"""Proccoli's settings: the library's ``Settings``
(``mamadingleberry_app.core.settings``) on Proccoli's schema, and the
carry-over from keys that were replaced (``migrate``).

The schema's XML is the source checkout's ``data/<APP_ID>.gschema.xml``
when there is one, compiled into ``build/schemas`` on demand and used
before the installed schema, which may be older (GSettings aborts the
whole program on a key it doesn't have). An installed Proccoli reads the
copy its package puts in ``glib-2.0/schemas``.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping, Optional

from mamadingleberry_app.core import settings as library

from .. import APP_ID

SOURCE_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_FILE = f"{APP_ID}.gschema.xml"
BUILD_DIR = SOURCE_ROOT / "build" / "schemas"


def source_schema_path() -> Optional[Path]:
    """The source checkout's schema XML, or None when installed."""
    p = SOURCE_ROOT / "data" / SCHEMA_FILE
    return p if p.is_file() else None


def installed_schema_path(env: Mapping[str, str] = os.environ) -> Optional[Path]:
    """The installed schema XML, found where GSettings looks for schemas."""
    dirs = [d for d in env.get("GSETTINGS_SCHEMA_DIR", "").split(":") if d]
    data = env.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    dirs += [str(Path(d) / "glib-2.0" / "schemas") for d in data.split(":") if d]
    for d in dirs:
        p = Path(d) / SCHEMA_FILE
        if p.is_file():
            return p
    return None


def compile_source_schema() -> Optional[Path]:
    """Compile the source checkout's schema into build/schemas (if stale)
    and return that folder, or None if it can't be done."""
    src = source_schema_path()
    return library.compile_schema(src, BUILD_DIR) if src else None


class Settings(library.Settings):
    """The library's settings with Proccoli's schema already named."""

    @classmethod
    def load(cls) -> "Settings":
        """Persistent settings when possible (the library's ``load``)."""
        return super().load(APP_ID, source_schema_path(), BUILD_DIR)

    @classmethod
    def in_memory(cls, overrides: Optional[dict[str, Any]] = None,
                  schema_path: Optional[Path] = None) -> "Settings":
        """Settings with the schema's defaults (and ``overrides``) that live
        only in this process, never touching dconf: tests, and the machine
        recorder, which isn't anyone's session."""
        path = schema_path or source_schema_path() or installed_schema_path()
        if path is None:
            raise RuntimeError(f"settings schema {APP_ID} is not installed")
        return super().in_memory(path, overrides, APP_ID)

    @classmethod
    def for_tests(cls, overrides: Optional[dict[str, Any]] = None,
                  schema_path: Optional[Path] = None) -> "Settings":
        """In-memory settings with schema defaults, never touching dconf."""
        return cls.in_memory(overrides, schema_path)

    @classmethod
    def in_memory_gio(cls, schema_dir: Path) -> "Settings":
        """Real Gio.Settings on a memory backend (to test that both stores
        behave the same)."""
        return super().in_memory_gio(source_schema_path(), schema_dir, APP_ID)


# The old *Refresh Speed* nicks -> the update interval that replaced them.
REFRESH_SPEED_TO_INTERVAL = {
    "very-slow": "5-seconds",      # was 4 s
    "slow": "2-seconds",
    "normal": "1-second",
    "fast": "1-second",            # was 0.5 s: too fast
    "very-fast": "1-second",       # was 0.25 s: too fast
}


def migrate(settings) -> list[str]:
    """Carry choices over from keys that were replaced, once (*Refresh Speed* became *Update Interval*). The old key is reset after,
    so this does nothing on later starts or a fresh install. Returns what
    it did, for the log."""
    done = []
    old = settings.get("refresh-speed")
    if old != settings.default("refresh-speed"):
        new = REFRESH_SPEED_TO_INTERVAL.get(old, "1-second")
        settings.set("update-interval", new)
        settings.reset("refresh-speed")
        done.append(f"refresh-speed {old} -> update-interval {new}")
    intel = settings.get("intel-gpu-top-interval")
    if intel in REFRESH_SPEED_TO_INTERVAL:
        new = REFRESH_SPEED_TO_INTERVAL[intel]
        settings.set("intel-gpu-top-interval", new)
        done.append(f"intel-gpu-top-interval {intel} -> {new}")
    return done

"""The machine recorder's settings, from ``/etc/proccoli/recorder.conf``.

The recorder that runs for the whole machine isn't anyone's session, so
it doesn't use a person's settings: an administrator sets these in a
key file, and each window shows them read-only::

    [Recorder]
    update-interval = 1-second
    history-max-size = 512
    history-detail-hours = 24

A missing file, key or section gives the defaults; a value that isn't
allowed is logged and replaced by its default.

The machine recorder (``proccoli --system``) runs as the ``proccoli``
system user and writes ``/var/lib/proccoli/history.sqlite3``, which the
``proccoli`` group may read. ``machine_profile`` pins these settings for
the recorder and for a window that follows it, so Preferences shows them
fixed; ``choose_recorder`` decides which recorder a window follows.
"""
from __future__ import annotations

import configparser
import dataclasses
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional

from mamadingleberry_app.core.sysroot import SysRoot

log = logging.getLogger(__name__)

CONFIG_PATH = "/etc/proccoli/recorder.conf"
SECTION = "Recorder"

# The update intervals a recorder can use (the adaptive speeds follow a
# window's activity, and the machine recorder has no window).
INTERVALS = ("1-second", "2-seconds", "3-seconds", "5-seconds", "10-seconds")
# The same limits as the per-user settings: MiB, and hours of full detail.
RANGES = {"history-max-size": (16, 4096), "history-detail-hours": (1, 168)}
DEFAULTS = {"update-interval": "1-second", "history-max-size": 512,
            "history-detail-hours": 24}
STATE_DIR = "/var/lib/proccoli"
HISTORY_NAME = "history.sqlite3"
GROUP = "proccoli"


def machine_state_dir(env: Mapping[str, str]) -> Path:
    """Where the machine recorder keeps its history: systemd's
    ``$STATE_DIRECTORY`` (its first entry) when the unit sets it, else
    ``/var/lib/proccoli``."""
    given = (env.get("STATE_DIRECTORY") or "").split(":")[0]
    return Path(given or STATE_DIR)


def machine_history_path(env: Optional[Mapping[str, str]] = None) -> Path:
    return machine_state_dir(env or {}) / HISTORY_NAME


def machine_pins(config: Mapping[str, object]) -> dict:
    """Profile pins that answer the recorder's keys from ``config``, and
    keep its history on (only an administrator turns it off, by stopping
    the unit)."""
    pins = {key: (lambda _v, value=value: value) for key, value in config.items()}
    pins["history"] = lambda _v: True
    return pins


def machine_profile(profile, config: Mapping[str, object]):
    """``profile`` with the machine's settings pinned and marked as the
    machine's (``Profile.machine_keys``)."""
    pins = machine_pins(config)
    return dataclasses.replace(profile, pins={**profile.pins, **pins},
                               machine_keys=frozenset(pins))


@dataclass(frozen=True)
class RecorderChoice:
    """Which recorder a window follows: the machine's (``machine``) or the
    person's own; ``history`` is what it reads, and ``earlier`` the
    person's own history for the times before the machine recorder's."""
    machine: bool
    history: Path
    earlier: Optional[Path] = None


def choose_recorder(machine_serves: bool, machine_readable: bool,
                    own_history: Path, machine_history: Path) -> RecorderChoice:
    """The machine recorder when it serves the readings and this person
    may read its history (a member of the ``proccoli`` group); their own
    otherwise."""
    if machine_serves and machine_readable:
        return RecorderChoice(True, machine_history, own_history)
    return RecorderChoice(False, own_history)


def read_machine_config(root: SysRoot, path: str = CONFIG_PATH) -> dict:
    """The settings in ``path`` (under ``root``), each key with a value
    allowed for it."""
    config = dict(DEFAULTS)
    text = root.read_text(path)
    if text is None:
        return config
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read_string(text, source=path)
    except configparser.Error as exc:
        log.warning("%s can't be read (%s): using the defaults", path, exc)
        return config
    if not parser.has_section(SECTION):
        return config
    section = parser[SECTION]
    if "update-interval" in section:
        value = section["update-interval"].strip()
        if value in INTERVALS:
            config["update-interval"] = value
        else:
            log.warning("%s: update-interval %r isn't one of %s: using %s",
                        path, value, ", ".join(INTERVALS), DEFAULTS["update-interval"])
    for key, (low, high) in RANGES.items():
        if key not in section:
            continue
        value = section[key].strip()
        if value.isdigit() and low <= int(value) <= high:
            config[key] = int(value)
        else:
            log.warning("%s: %s %r isn't a whole number from %d to %d: using %d",
                        path, key, value, low, high, DEFAULTS[key])
    return config

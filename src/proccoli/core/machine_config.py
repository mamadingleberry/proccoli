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
"""
from __future__ import annotations

import configparser
import logging

from .sysroot import SysRoot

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

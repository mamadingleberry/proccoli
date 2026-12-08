"""Proccoli's logs, on the shared library's logging (``applog``,
``runtime``, ``watchdog`` in ``mamadingleberry_app.core``).

What's Proccoli's own is here: its folder under ``$XDG_STATE_HOME``, a
file per program (``proccoli.log`` for the recorder, ``proccoli-gui.log``
for the window) and the ``proccoli`` logger, which every module's
``logging.getLogger(__name__)`` sits under, so GTK's own warnings stay
out of the file.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Mapping, Optional

from mamadingleberry_app.core import applog
from mamadingleberry_app.core.runtime import Runtime

from .. import COLLECTOR, WINDOW

FOLDER = COLLECTOR          # ~/.local/state/proccoli
LOGGER = "proccoli"         # the package's logger
# The settings the library's file log and performance log read, by name:
# the schema must keep them.
SETTINGS_KEYS = ("log-level", "log-max-size", "log-performance-interval")


def log_path(program: str = WINDOW, env: Mapping[str, str] = os.environ,
             home: Optional[Path] = None) -> Path:
    """``$XDG_STATE_HOME/proccoli/<program>.log``; the window's by default."""
    return applog.log_path(FOLDER, program, env=env, home=home)


def logger(child: Optional[str] = None) -> logging.Logger:
    """The ``proccoli`` logger, or one under it (``performance``)."""
    return logging.getLogger(LOGGER if child is None else f"{LOGGER}.{child}")


def runtime(settings, path: Path, **kwargs) -> Runtime:
    """A program's log file, stall watchdog and exception hook, on the
    ``proccoli`` logger; ``start()`` it."""
    return Runtime(settings, path, logger(), **kwargs)


def performance_log(sysroot, clk_tck: int, ticker, settings) -> applog.PerformanceLog:
    """Proccoli's own CPU time, memory and threads, every
    ``log-performance-interval`` minutes."""
    return applog.PerformanceLog(sysroot, clk_tck, ticker, settings, logger("performance"))

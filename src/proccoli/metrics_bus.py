"""Where the recorder's D-Bus service lives: its bus name, object path
and interface. Kept apart from ``metrics_service`` so a client (the
window, ``proccoli --watch``, the browser view) can find the recorder
without loading the service or every device module, and every reader
follows the same one (``find_recorder``)."""

from pathlib import Path
from typing import Mapping, Optional

from . import APP_ID
from .core.machine_config import RecorderChoice, choose_recorder, machine_history_path

BUS_NAME = f"{APP_ID}.Metrics"
OBJECT_PATH = "/" + BUS_NAME.replace(".", "/")
INTERFACE = BUS_NAME


def find_recorder(system, own_history: Path, machine_history: Path) -> RecorderChoice:
    """Which recorder a reader follows: the one rule for the window,
    ``--watch`` and the browser view. The machine recorder when it serves
    the readings and this person may read its history (a member of the
    ``proccoli`` group); their own otherwise. ``system`` is ``System``
    (``bus_name_owned``, ``readable``)."""
    return choose_recorder(system.bus_name_owned(BUS_NAME, system_bus=True),
                           system.readable(machine_history), own_history, machine_history)


def default_recorder(system=None, env: Optional[Mapping[str, str]] = None) -> RecorderChoice:
    """``find_recorder`` with this person's and the machine's history
    files, as the programs use it."""
    import os

    from .core.history_store import history_path
    if system is None:
        from .core.system import System
        system = System()
    env = os.environ if env is None else env
    return find_recorder(system, history_path(env), machine_history_path(env))


def recorder_connection(choice: Optional[RecorderChoice] = None):
    """The bus of the recorder ``choice`` follows (None: ``default_recorder()``):
    the system bus for the machine's, the session bus for a person's
    own. Raises ``GLib.Error`` when that bus can't be reached."""
    from gi.repository import Gio
    if choice is None:
        choice = default_recorder()
    return Gio.bus_get_sync(Gio.BusType.SYSTEM if choice.machine else Gio.BusType.SESSION, None)

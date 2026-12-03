"""The operating-system services Proccoli uses, behind one injectable object.

File reads of /proc and /sys go through ``SysRoot``. Everything else that
touches the OS goes through ``System``:

- finding programs
- sending signals
- user names, credentials and file capabilities
- clock ticks
- priorities and CPU affinity
- child processes, both one-shot and streaming
- desktop-file lookups
- file locks (who writes the history)
- Bluetooth, from BlueZ on the system bus

``System`` is made of parts, one class each: ``Programs``, ``Locks``,
``ProcessControl``, ``ChildProcesses``, ``AppLauncher``, ``OldExtension``,
``Disks`` and ``Bluetooth``. Production code receives a ``System`` from the
composition root (``proccoli.context``); tests pass a fake with the same
methods (``tests/helpers.FakeSystem``, which a test keeps in step).
"""

from __future__ import annotations

import os
import pwd
import shutil
from dataclasses import dataclass
from typing import Callable, Optional, Sequence

# (return code, stdout, stderr)
RunCallback = Callable[[int, str, str], None]


@dataclass
class AppInfo:
    """What the Apps page shows for an app, from its .desktop file."""
    name: str
    icon: object = None          # Gio.Icon
    description: str = ""


def restart_command(argv0: str, interpreter: str,
                    runnable: bool) -> tuple[str, list[str]]:
    """How to start Proccoli again, as ``(program, argv)`` for ``execv``.

    - Started as a module (argv[0] is the package's ``__main__.py``):
      ``python3 -m proccoli``.
    - Started from its launcher (``runnable``: an executable file): run the
      launcher itself, not the interpreter with the launcher as argument.
      The kernel names a process after the program it runs, so going
      through the interpreter would list the window as "python3".
    - Otherwise (a script that isn't executable): the interpreter with it.
    """
    if os.path.basename(argv0) == "__main__.py":
        return interpreter, [interpreter, "-m", "proccoli"]
    if runnable:
        return argv0, [argv0]
    return interpreter, [interpreter, argv0]


class Programs:
    """Finding and starting programs, the user's credentials, user names, clock ticks."""

    def __init__(self) -> None:
        self._user_names: dict[int, str] = {}

    def which(self, name: str) -> Optional[str]:
        return shutil.which(name)

    def trusted_executable(self, path: str) -> bool:
        """Whether only root can change ``path`` and its directories, so it
        may be run through pkexec (``core.trust``)."""
        from .trust import is_trusted_path
        return is_trusted_path(path)

    def restart_self(self, args) -> None:
        """Replace this process with a fresh Proccoli (*Restart Now*),
        started the way this one was: the installed launcher, or
        ``python3 -m proccoli`` from a checkout."""
        import sys
        argv0 = sys.argv[0]
        runnable = os.path.isfile(argv0) and os.access(argv0, os.X_OK)
        program, argv = restart_command(argv0, sys.executable, runnable)
        os.execv(program, [*argv, *args])

    def geteuid(self) -> int:
        return os.geteuid()

    def has_file_capabilities(self, path: str) -> bool:
        """Whether ``path`` carries file capabilities (``setcap``)."""
        try:
            return bool(os.getxattr(path, "security.capability"))
        except OSError:
            return False

    def user_name(self, uid: Optional[int]) -> str:
        if uid is None:
            return ""
        if uid not in self._user_names:
            try:
                self._user_names[uid] = pwd.getpwuid(uid).pw_name
            except KeyError:
                self._user_names[uid] = str(uid)
        return self._user_names[uid]

    def clk_tck(self) -> int:
        return os.sysconf("SC_CLK_TCK")

    def machine(self) -> str:
        return os.uname().machine


class Locks:
    """File locks (who writes the history)."""

    def try_lock(self, path) -> Optional[int]:
        """An exclusive lock on ``path`` (created 0600), or None when
        another process (or another open of it) holds it. The kernel frees
        it when the holder exits, so it can't go stale."""
        import fcntl
        os.makedirs(os.path.dirname(os.fspath(path)), mode=0o700, exist_ok=True)
        fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return None
        return fd

    def release_lock(self, handle: int) -> None:
        import fcntl
        try:
            fcntl.flock(handle, fcntl.LOCK_UN)
        finally:
            os.close(handle)


class ProcessControl:
    """Signals, priorities and CPU affinity of other processes."""

    def kill(self, pid: int, sig: int) -> None:
        os.kill(pid, sig)

    def get_priority(self, pid: int) -> int:
        return os.getpriority(os.PRIO_PROCESS, pid)

    def set_priority(self, pid: int, nice: int) -> None:
        os.setpriority(os.PRIO_PROCESS, pid, nice)

    def get_affinity(self, pid: int) -> set[int]:
        return set(os.sched_getaffinity(pid))

    def set_affinity(self, pid: int, cpus: set[int]) -> None:
        os.sched_setaffinity(pid, cpus)


class ChildProcesses:
    """Child processes, one-shot and streaming."""

    def stream_reader(self):
        """A new ``StreamReader`` (JSON records from a long-running child)."""
        from .runner import StreamReader
        return StreamReader()

    def spawn_reading(self, argv: Sequence[str]) -> Optional[int]:
        """Start ``argv`` and return the read end of its standard output
        (the caller's to close), or None if it can't start. It isn't
        waited for here; it's reaped when it exits. For a stream another
        process reads (the recorder, sent the fd over D-Bus)."""
        from gi.repository import Gio, GLib
        try:
            proc = Gio.Subprocess.new(list(argv), Gio.SubprocessFlags.STDOUT_PIPE)
        except GLib.Error:
            return None
        stream = proc.get_stdout_pipe()
        fd = os.dup(stream.get_fd())
        stream.close(None)
        proc.wait_async(None, lambda p, r: p.wait_finish(r))
        return fd

    def run(self, argv: Sequence[str], timeout: float = 30) -> tuple[int, str, str]:
        """Run ``argv`` and wait: ``(rc, stdout, stderr)``. For the command
        line, which has no main loop; the window uses ``run_async``."""
        import subprocess
        try:
            done = subprocess.run(list(argv), capture_output=True, text=True, timeout=timeout)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return 127, "", str(exc)
        return done.returncode, done.stdout, done.stderr

    def run_async(self, argv: Sequence[str], callback: RunCallback) -> None:
        """Run ``argv`` without blocking the main loop (pkexec prompts can
        take a while); ``callback(rc, stdout, stderr)`` runs on the main loop."""
        from gi.repository import Gio, GLib

        try:
            proc = Gio.Subprocess.new(list(argv), Gio.SubprocessFlags.STDOUT_PIPE
                                      | Gio.SubprocessFlags.STDERR_PIPE)
        except GLib.Error as exc:
            # (exc is unbound after this block: capture the message now.)
            message = exc.message
            GLib.idle_add(lambda: callback(127, "", message) and False)
            return

        def done(p, result):
            try:
                _ok, out, err = p.communicate_utf8_finish(result)
            except GLib.Error as exc:
                callback(127, "", exc.message)
                return
            callback(p.get_exit_status() if p.get_if_exited() else -1,
                     out or "", err or "")

        proc.communicate_utf8_async(None, None, done)


class SessionBus:
    """Calls on the session bus, for the parts that talk to the desktop."""

    def _session_call(self, dest: str, path: str, iface: str, method: str, args=None,
                      reply: Optional[str] = None, timeout_ms: int = 1000,
                      system_bus: bool = False):
        """A session-bus (or ``system_bus``) call; its unpacked reply, or
        None on any error."""
        from gi.repository import Gio, GLib
        bus = Gio.BusType.SYSTEM if system_bus else Gio.BusType.SESSION
        try:
            result = Gio.bus_get_sync(bus, None).call_sync(
                dest, path, iface, method, args,
                GLib.VariantType(reply) if reply else None,
                Gio.DBusCallFlags.NO_AUTO_START, timeout_ms, None)
        except GLib.Error:
            return None
        return result.unpack() if result is not None else ()

    def bus_name_owned(self, name: str, system_bus: bool = False) -> bool:
        """Whether ``name`` has an owner on the session bus (or the system
        bus): False when the bus can't be reached."""
        from gi.repository import GLib
        reply = self._session_call("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                   "org.freedesktop.DBus", "NameHasOwner",
                                   GLib.Variant("(s)", (name,)), "(b)",
                                   system_bus=system_bus)
        return bool(reply and reply[0])

    @staticmethod
    def readable(path) -> bool:
        """Whether this process may read the file at ``path``."""
        return os.access(path, os.R_OK)


class AppLauncher(SessionBus):
    """Desktop files: what an app is."""

    @staticmethod
    def _desktop_info(app_id: str):
        import gi
        try:   # GLib >= 2.80 moved DesktopAppInfo to GioUnix
            gi.require_version("GioUnix", "2.0")
            from gi.repository import GioUnix
            cls = GioUnix.DesktopAppInfo
        except (ImportError, ValueError, AttributeError):
            from gi.repository import Gio
            cls = Gio.DesktopAppInfo
        try:
            return cls.new(f"{app_id}.desktop")
        except TypeError:
            return None

    def desktop_app(self, app_id: str) -> Optional[AppInfo]:
        """Name, icon and description from ``<app_id>.desktop``, or None."""
        info = self._desktop_info(app_id)
        if info is None:
            return None
        return AppInfo(info.get_display_name() or info.get_name() or app_id,
                       info.get_icon(), info.get_description() or "")


OLD_EXTENSION_UUID = "proccoli-windows@mamadingleberry.github.io"


class OldExtension(SessionBus):
    """Proccoli's GNOME Shell extension (*Switch To*), no longer shipped: a
    copy in the person's own extensions folder is removed."""

    @staticmethod
    def _user_extensions_dir():
        from pathlib import Path
        data = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
        return Path(data) / "gnome-shell" / "extensions"

    def user_extension_installed(self, uuid: str) -> bool:
        return (self._user_extensions_dir() / uuid / "metadata.json").is_file()

    def remove_user_extension(self, uuid: str) -> bool:
        """Uninstall the person's own copy of extension ``uuid``: through
        GNOME Shell (which also drops it from the enabled list), or, when
        the Shell can't be reached, by removing its folder."""
        from gi.repository import GLib
        reply = self._session_call("org.gnome.Shell", "/org/gnome/Shell",
                                   "org.gnome.Shell.Extensions", "UninstallExtension",
                                   GLib.Variant("(s)", (uuid,)), "(b)")
        if reply and reply[0]:
            return True
        try:
            shutil.rmtree(self._user_extensions_dir() / uuid)
        except OSError:
            return False
        return True


class Disks:
    """Free space where files are about to be written."""

    def free_bytes(self, path) -> Optional[int]:
        """Bytes free for this user on ``path``'s file system; None if
        it can't be told."""
        try:
            return shutil.disk_usage(str(path)).free
        except OSError:
            return None


class Bluetooth(SessionBus):
    """Bluetooth adapters and devices, from BlueZ on the system bus."""

    BLUEZ = "org.bluez"

    def bluetooth_available(self) -> bool:
        """Whether BlueZ is running (it owns its name on the system bus)."""
        return self.bus_name_owned(self.BLUEZ, system_bus=True)

    def bluez_objects(self) -> Optional[dict]:
        """BlueZ's objects as ``{path: {interface: {property: value}}}``
        (its ``GetManagedObjects``), or None when it can't be asked. The
        call is short and never starts BlueZ, so a missing BlueZ costs
        nothing."""
        reply = self._session_call(self.BLUEZ, "/", "org.freedesktop.DBus.ObjectManager",
                                   "GetManagedObjects", None, "(a{oa{sa{sv}}})",
                                   timeout_ms=300, system_bus=True)
        return reply[0] if reply else None

    # The kernel's ``HCIGETDEVINFO`` request and the size of the
    # ``struct hci_dev_info`` it fills.
    HCIGETDEVINFO = 0x800448D3
    HCI_DEV_INFO_SIZE = 92

    def hci_dev_info(self, index: int) -> Optional[bytes]:
        """Adapter ``hciN``'s ``struct hci_dev_info`` (its state and
        traffic counters, what ``hciconfig -a`` prints), or None when it
        can't be read. A raw HCI socket needs no rights for this."""
        import fcntl
        import socket
        try:
            with socket.socket(socket.AF_BLUETOOTH, socket.SOCK_RAW,
                               socket.BTPROTO_HCI) as sock:
                buf = bytearray(self.HCI_DEV_INFO_SIZE)
                buf[0:2] = index.to_bytes(2, "little")
                fcntl.ioctl(sock.fileno(), self.HCIGETDEVINFO, buf)
                return bytes(buf)
        except (OSError, AttributeError):         # no Bluetooth in the kernel
            return None


class System(Programs, Locks, ProcessControl, ChildProcesses, AppLauncher, OldExtension,
             Disks, Bluetooth):
    """Every OS service in one object, the one the composition root hands
    out. Each part is its own class above, so a part can be read, tested
    and replaced on its own; callers (and ``FakeSystem``) see one flat
    interface."""

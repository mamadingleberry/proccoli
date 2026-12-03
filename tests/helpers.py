"""Shared test helpers."""

from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from typing import Mapping, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mamadingleberry_app.core.sysroot import SysRoot  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")
LAPTOP = os.path.join(FIXTURES, "alderlake-laptop")
# An AMD Ryzen 3 4300U: the Renoir APU's amdgpu files (70).
RENOIR = os.path.join(FIXTURES, "renoir-apu")


def _prepare_headless_display() -> None:
    """Make widget tests see what the app sees: a font DPI (Broadway has
    none, so libadwaita 1.5's ``sp`` breakpoints would never match: see
    ``mamadingleberry_app.ui.compat.ensure_font_dpi()``) and the app's own CSS, which
    ``Application`` installs (the legend's compact slots)."""
    if os.environ.get("PROCCOLI_UI_TESTS") != "1":
        return
    import gi
    gi.require_version("Gtk", "4.0")
    from gi.repository import Gtk
    if Gtk.init_check():
        from mamadingleberry_app.ui.compat import ensure_font_dpi
        from proccoli.ui.style import install_css
        ensure_font_dpi(Gtk.Settings.get_default())
        install_css()


_prepare_headless_display()


def pump(until=lambda: False, timeout: float = 2.0) -> bool:
    """Run the main loop until ``until()`` is true or ``timeout`` seconds
    pass; returns ``until()``."""
    import time
    from gi.repository import GLib
    ctx = GLib.MainContext.default()
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        while ctx.pending():
            ctx.iteration(False)
        if until():
            return True
        time.sleep(0.01)
    return until()


def resize_or_skip(test: unittest.TestCase, win, width: int, height: int) -> None:
    """``resize_window``, failing the test if the size never arrives, or
    skipping it if the size is larger than the headless screen.

    GTK 4.14's Broadway (Ubuntu 24.04) keeps windows within its 1024×768
    screen, while newer Broadway doesn't. The layout arithmetic behind such
    tests is also unit-tested without a display (``test_layout``)."""
    if resize_window(win, width, height):
        return
    from gi.repository import Gdk
    monitors = Gdk.Display.get_default().get_monitors()
    if monitors.get_n_items():
        screen = monitors.get_item(0).get_geometry()
        if width > screen.width or height > screen.height:
            test.skipTest(f"the headless screen ({screen.width}×{screen.height}) "
                          f"can't hold a {width}×{height} window with this GTK")
    test.fail(f"the window never became {width}×{height}")


def resize_window(win, width: int, height: int) -> bool:
    """Resize a window that is already on screen; True once it has the size.

    GTK 4.14's Broadway backend (Ubuntu 24.04) ignores ``set_default_size``
    on a mapped window, so if the size doesn't arrive, show the window again
    at the new size. Newer GTK resizes in place."""
    win.set_default_size(width, height)
    def arrived():
        return (win.get_width(), win.get_height()) == (width, height)
    if pump(arrived, timeout=0.5):
        return True
    win.set_visible(False)
    win.present()
    return pump(arrived, timeout=3.0)


def descendants(widget):
    """Every widget under ``widget`` (depth first), for UI tests."""
    child = widget.get_first_child()
    while child is not None:
        yield child
        yield from descendants(child)
        child = child.get_next_sibling()


class FakeRoot:
    """A writable fake filesystem root for SysRoot-based code.

        root = FakeRoot(self, {"/proc/stat": "cpu 1 2 3 4\\n"},
                        links={"/sys/class/net/eth0/device/driver": "../e1000e"},
                        dirs=["/sys/class/net/wlan0/wireless"])
        monitor = Thing(root.sysroot)
        root.write("/proc/stat", "cpu 2 3 4 5\\n") # next sample
    """

    def __init__(self, test: unittest.TestCase, files: Mapping[str, str] = (),
                 links: Optional[Mapping[str, str]] = None, dirs=()) -> None:
        tmp = tempfile.TemporaryDirectory()
        test.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.sysroot = SysRoot(self.dir)
        for path, text in dict(files).items():
            self.write(path, text)
        for path, target in (links or {}).items():
            self.link(path, target)
        for d in dirs:
            os.makedirs(self.sysroot.path(d), exist_ok=True)

    def write(self, path: str, text: str) -> None:
        p = self.sysroot.path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def write_bytes(self, path: str, data: bytes) -> None:
        p = self.sysroot.path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def link(self, path: str, target: str) -> None:
        p = self.sysroot.path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        if os.path.lexists(p):
            os.remove(p)
        os.symlink(target, p)

    def remove(self, path: str) -> None:
        import shutil
        p = self.sysroot.path(path)
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p)
        elif os.path.lexists(p):
            os.remove(p)


class FakeSystem:
    """Stands in for proccoli.core.system.System. Records every call that would
    change something (signals, priorities, child processes) and answers
    queries from attributes tests can set."""

    def __init__(self, programs: Optional[dict] = None, euid: int = 1000,
                 capabilities: bool = False, users: Optional[dict] = None,
                 apps: Optional[dict] = None, machine: str = "x86_64") -> None:
        self.programs = programs if programs is not None else {}
        self.euid = euid
        self.capabilities = capabilities
        self.users = users if users is not None else {0: "root", 1000: "user"}
        self.apps = apps if apps is not None else {}
        self._machine = machine
        self.killed: list[tuple[int, int]] = []
        self.denied_pids: set[int] = set()
        self.priorities: dict[int, int] = {}
        self.affinities: dict[int, set] = {}
        self.runs: list[list[str]] = []
        self.spawned: list[tuple[list[str], int]] = []   # spawn_reading: (argv, write end)
        self.run_results: list[tuple[int, str, str]] = []   # queued (rc, out, err)
        self.readers: list = []
        # Paths only root can change (core.trust): anything under /usr by
        # default, so the usual fixtures look like a system install.
        self.trusted: Optional[set] = None
        # File locks: share one dict between fakes to stand for one machine.
        self.locks: dict = {}
        self.session_names: set = set()      # bus names owned on the session bus
        self.system_names: set = set()       # ... and on the system bus
        self.unreadable: set = set()         # paths this process may not read
        # BlueZ's object tree ({path: {interface: {property: value}}}), or
        # None for no BlueZ; ``bluez_tree()`` builds one.
        self.bluez: Optional[dict] = None
        # Adapter index -> ``struct hci_dev_info``; ``hci_info()`` builds one.
        self.hci: dict = {}

    def bus_name_owned(self, name, system_bus=False):
        return name in (self.system_names if system_bus else self.session_names)

    def bluetooth_available(self):
        return self.bluez is not None

    def bluez_objects(self):
        return self.bluez

    def hci_dev_info(self, index):
        return self.hci.get(index)

    def readable(self, path):
        return str(path) not in self.unreadable and os.path.exists(path)

    def which(self, name):
        return self.programs.get(name)

    def trusted_executable(self, path):
        if self.trusted is not None:
            return path in self.trusted
        return path.startswith(("/usr/", "/bin/", "/sbin/"))

    def geteuid(self):
        return self.euid

    def restart_self(self, args):
        self.restarts = getattr(self, "restarts", []) + [list(args)]

    def has_file_capabilities(self, path):
        return self.capabilities

    def user_name(self, uid):
        return "" if uid is None else self.users.get(uid, str(uid))

    def clk_tck(self):
        return 100

    def machine(self):
        return self._machine

    def _check(self, pid):
        import errno
        if pid in self.denied_pids:
            raise PermissionError(errno.EPERM, "Operation not permitted")

    def kill(self, pid, sig):
        self._check(pid)
        self.killed.append((pid, sig))

    def get_priority(self, pid):
        return self.priorities.get(pid, 0)

    def set_priority(self, pid, nice):
        self._check(pid)
        self.priorities[pid] = nice

    def get_affinity(self, pid):
        return self.affinities.get(pid, set(range(4)))

    def set_affinity(self, pid, cpus):
        self._check(pid)
        self.affinities[pid] = set(cpus)

    def try_lock(self, path):
        key = str(path)
        if key in self.locks:
            return None
        token = object()
        self.locks[key] = token
        return token

    def release_lock(self, handle):
        for key, token in list(self.locks.items()):
            if token is handle:
                del self.locks[key]

    def stream_reader(self):
        reader = FakeStreamReader()
        self.readers.append(reader)
        return reader

    def run_async(self, argv, callback):
        callback(*self.run(argv))

    def spawn_reading(self, argv):
        """A pipe whose write end tests keep in ``self.spawned``."""
        self.runs.append(list(argv))
        if getattr(self, "spawn_fails", False):
            return None
        read, write = os.pipe()
        self.spawned.append((list(argv), write))
        return read

    def run(self, argv, timeout=30):
        self.runs.append(list(argv))
        return self.run_results.pop(0) if self.run_results else (0, "", "")

    def desktop_app(self, app_id):
        return self.apps.get(app_id)

    def free_bytes(self, path):
        return getattr(self, "free", None)

    def user_extension_installed(self, uuid):
        return getattr(self, "user_extension", False)

    def remove_user_extension(self, uuid):
        self.user_extension = False
        self.removed_extension = uuid
        return True

    def enable_extension_at_login(self, uuid):
        self.enabled_at_login = uuid
        return True

    def session_type(self):
        return self.session

    def wmctrl_list(self):
        return self.wmctrl

    def wmctrl_activate(self, window_id):
        self.raised = getattr(self, "raised", []) + [window_id]
        return True


class FakeStreamReader:
    """A StreamReader whose records tests push with ``feed()``."""

    def __init__(self) -> None:
        from gi.repository import GObject  # noqa: F401
        self.started: Optional[tuple] = None
        self.stopped = False
        self._handlers: dict[int, tuple[str, object]] = {}
        self._next_id = 0

    def connect(self, signal, callback):
        assert signal in ("record", "exited"), signal
        self._next_id += 1
        self._handlers[self._next_id] = (signal, callback)
        return self._next_id

    def disconnect(self, handler):
        del self._handlers[handler]

    def _callbacks(self, signal):
        return [cb for sig, cb in list(self._handlers.values()) if sig == signal]

    def start(self, argv, elevate=False):
        self.started = (list(argv), elevate)

    def start_generator(self, make, interval_s):
        self.started = ("generator", interval_s)

    def start_fd(self, fd):
        self.started = ("fd", fd)

    def stop(self):
        self.stopped = True

    def feed(self, record):
        for cb in self._callbacks("record"):
            cb(self, record)

    def exit(self, rc, stderr="", count=0):
        for cb in self._callbacks("exited"):
            cb(self, rc, stderr, count)


def make_context(test: unittest.TestCase, *, demo: bool = False, sysroot=None,
                 system=None, settings=None, pci=None, helper_command=None,
                 gpu_registry=None, remote=False, demo_computer=False):
    """An AppContext built by the real composition root, with fakes: test
    settings, a FakeSystem, a fixture SysRoot and no NetworkManager. With
    ``demo``, only the demo GPUs and device unless ``demo_computer``
    (then the made-up computer replaces the fixture and the fake system)."""
    from proccoli.context import build_context
    from proccoli.core import pciids
    from proccoli.core.settings import Settings

    computer = demo and demo_computer
    ctx = build_context(
        settings or Settings.for_tests(), demo=demo, demo_computer=computer,
        system=system or (None if computer else FakeSystem()),
        sysroot=sysroot or (None if computer else SysRoot(LAPTOP)),
        pci=pci or pciids.load(os.path.join(FIXTURES, "pci", "pci.ids")),
        helper_command=helper_command, connection_name=None, gpu_registry=gpu_registry,
        remote=remote)
    test.addCleanup(ctx.stop)
    return ctx


def app_library_path() -> Optional[str]:
    """The folder holding the mamadingleberry_app package this run imports,
    for a child process whose path is set by hand; None when it isn't found."""
    try:
        import mamadingleberry_app
    except ImportError:
        return None
    return os.path.dirname(os.path.dirname(os.path.abspath(mamadingleberry_app.__file__)))


def with_app_library(path: str) -> str:
    """``path`` for PYTHONPATH, with the library's folder after it."""
    library = app_library_path()
    return path + os.pathsep + library if library else path


def read_file(path) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class FakeStyleManager:
    """Stands in for ``Adw.StyleManager`` (``ui.theme.Theme`` tests): a
    desktop whose light/dark preference is ``system_dark``."""

    def __init__(self, system_dark: bool = False, accent=(0.2, 0.5, 0.9)) -> None:
        from gi.repository import GObject

        class _Notifier(GObject.Object):
            dark = GObject.Property(type=bool, default=False)
            accent_color = GObject.Property(type=int, default=0)   # a change counter
        self._obj = _Notifier()
        self.system_dark = system_dark
        self.scheme = None
        self.accent = accent
        self.active: set[int] = set()    # connected handler ids (leak checks)
        self._obj.dark = system_dark

    def connect(self, signal, callback):
        handler = self._obj.connect(signal, lambda *_: callback(self))
        self.active.add(handler)
        return handler

    def disconnect(self, handler):
        self._obj.disconnect(handler)
        self.active.discard(handler)

    def set_color_scheme(self, scheme) -> None:
        from gi.repository import Adw
        self.scheme = scheme
        dark = {Adw.ColorScheme.FORCE_DARK: True,
                Adw.ColorScheme.FORCE_LIGHT: False}.get(scheme, self.system_dark)
        if dark != self._obj.dark:
            self._obj.dark = dark

    def set_system_dark(self, dark: bool) -> None:
        """The desktop switches style."""
        from gi.repository import Adw
        self.system_dark = dark
        if self.scheme in (None, Adw.ColorScheme.DEFAULT):
            self._obj.dark = dark

    def get_dark(self) -> bool:
        return self._obj.dark

    def get_accent_color_rgba(self):
        from types import SimpleNamespace
        r, g, b = self.accent
        return SimpleNamespace(red=r, green=g, blue=b, alpha=1.0)

    def set_accent(self, rgb) -> None:
        """The desktop's accent color changes."""
        self.accent = rgb
        self._obj.accent_color += 1



class PrivateBus:
    """A dbus-daemon of the tests' own, reached by address: the
    process's session bus, which GTK applications in other tests use, is
    never touched (Gio.TestDBus would replace it for the whole run).

        bus = PrivateBus # in setUpClass; bus.stop() in tearDownClass
        conn = bus.connect(test) # closed at the test's end
    """

    # A bus of its own: no service folders, so nothing installed on this
    # machine (proccoli' D-Bus activation file included) can ever
    # be started on it.
    CONFIG = """<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-Bus Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig>
  <type>session</type>
  <listen>unix:tmpdir=/tmp</listen>
  <auth>EXTERNAL</auth>
  <policy context="default">
    <allow send_destination="*" eavesdrop="true"/>
    <allow eavesdrop="true"/>
    <allow own="*"/>
  </policy>
</busconfig>
"""

    def __init__(self) -> None:
        import subprocess
        self._config = tempfile.NamedTemporaryFile("w", suffix=".conf", delete=False)
        self._config.write(self.CONFIG)
        self._config.close()
        self.daemon = subprocess.Popen(["dbus-daemon", f"--config-file={self._config.name}",
                                        "--nofork", "--print-address=1"],
                                       stdout=subprocess.PIPE, text=True)
        self.address = self.daemon.stdout.readline().strip()

    def connect(self, test):
        from gi.repository import Gio
        conn = Gio.DBusConnection.new_for_address_sync(
            self.address, Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
            | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION, None, None)
        test.addCleanup(lambda: conn.is_closed() or conn.close_sync(None))
        return conn

    def stop(self) -> None:
        self.daemon.terminate()
        self.daemon.wait(5)
        self.daemon.stdout.close()
        os.unlink(self._config.name)


class PrivateBusTest(unittest.TestCase):
    """A test case whose class shares a ``PrivateBus``, ``self.bus``."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.bus = PrivateBus()

    @classmethod
    def tearDownClass(cls):
        cls.bus.stop()
        super().tearDownClass()


def pump_until(until, timeout: float = 5.0) -> bool:
    """``pump`` with a longer default wait, for work on other threads."""
    return pump(until, timeout)


def bluez_tree(adapters=(("hci0", True),), devices=()) -> dict:
    """A BlueZ object tree as ``System.bluez_objects()`` gives it.
    ``adapters``: (name, powered) pairs; ``devices``: dicts with
    ``adapter``, ``address``, ``name``, ``icon``, ``connected``, and
    optionally ``battery``, ``codec`` (A2DP codec number), ``vendor``
    (a vendor codec's configuration bytes), ``uuid`` and ``playing``
    (the audio link sending sound)."""
    tree = {"/org/bluez": {"org.bluez.AgentManager1": {}}}
    for name, powered in adapters:
        tree[f"/org/bluez/{name}"] = {"org.bluez.Adapter1": {
            "Address": "00:00:00:00:00:01", "Alias": "test-machine",
            "Powered": powered, "Discoverable": False, "Discovering": False}}
    for d in devices:
        adapter = f"/org/bluez/{d.get('adapter', 'hci0')}"
        path = f"{adapter}/dev_{d['address'].replace(':', '_')}"
        interfaces = {"org.bluez.Device1": {
            "Address": d["address"], "Name": d["name"], "Alias": d["name"],
            "Icon": d.get("icon", ""), "Connected": d.get("connected", True),
            "Paired": True, "Adapter": adapter}}
        if d.get("battery") is not None:
            interfaces["org.bluez.Battery1"] = {"Percentage": d["battery"]}
        tree[path] = interfaces
        if d.get("codec") is not None:
            tree[f"{path}/fd0"] = {"org.bluez.MediaTransport1": {
                "Device": path, "Codec": d["codec"],
                "State": "active" if d.get("playing") else "idle",
                "UUID": d.get("uuid", "0000110b-0000-1000-8000-00805f9b34fb"),
                "Configuration": bytes(d.get("vendor", b""))}}
    return tree


def hci_info(index=0, up=True, rx=0, tx=0) -> bytes:
    """A ``struct hci_dev_info`` as ``System.hci_dev_info`` gives it: the
    kernel's layout, with only the fields Proccoli reads filled in."""
    import struct
    return struct.pack("<H8s6sIB8s3xIIIHHHH10I", index, f"hci{index}".encode(), bytes(6),
                       1 if up else 0, 1, bytes(8), 0, 0, 0, 0, 0, 0, 0,
                       0, 0, 0, 0, 0, 0, 0, 0, rx % 2**32, tx % 2**32)

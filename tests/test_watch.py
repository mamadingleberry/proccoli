"""``proccoli --watch``: the client of the recorder (on a private bus),
the view's state, the log follower, the renderer, the main loop with a
fake terminal, and one real session in a pseudo-terminal. No display
needed."""

import argparse
import io
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from gi.repository import GLib  # noqa: E402

from helpers import (RENOIR, FakeRoot, FakeSystem, PrivateBus, pump_until,  # noqa: E402
                     with_app_library)
from proccoli import metrics  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402
from proccoli.devices.base import Snapshot  # noqa: E402
from proccoli.metrics_service import MetricsService  # noqa: E402
from proccoli.processes.monitor import ProcessMonitor  # noqa: E402
from proccoli.watch import render as R  # noqa: E402
from proccoli.watch.client import Reading, WatchClient, gpu_use, print_updates  # noqa: E402
from proccoli.watch.journal import ARGV, JournalFollower, journal_line  # noqa: E402
from proccoli.watch.logs import LogFollower  # noqa: E402
from proccoli.watch.state import ProcessRow, WatchState  # noqa: E402
from proccoli.watch.terminal import STYLES, WatchApp, attributes, key_name, log_files  # noqa: E402
from test_metrics_service import collector_context  # noqa: E402

SRC = os.path.join(os.path.dirname(__file__), "..", "src")


def text(line):
    return "".join(t for t, _s in line)


def screen(state, width=80, height=24):
    return [text(line) for line in R.render(state, width, height)]


def row(name, pid, cpu=0.0, memory=0, user="user", gpu=None):
    return ProcessRow(name, pid, user, cpu, memory, gpu)


# -- the client ---------------------------------------------------------------------

class ClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bus = PrivateBus()

    @classmethod
    def tearDownClass(cls):
        cls.bus.stop()

    def serve(self, service_class=MetricsService):
        ctx = collector_context(self, RENOIR)
        ctx.start()
        service = service_class(ctx.devices, ctx.ticker, settings=ctx.settings)
        service.start(self.bus.connect(self))
        self.addCleanup(service.stop)
        return ctx, service

    def test_watch_prints_each_update(self):
        ctx, _service = self.serve()
        lines = []
        loop = GLib.MainLoop()
        GLib.timeout_add(50, lambda: ctx.ticker.tick_now() or True)
        n = print_updates(lines.append, loop=loop, connection=self.bus.connect(self), count=2)
        self.assertEqual(n, 2)
        self.assertEqual(lines[0], "3 devices: cpu, memory, gpu-0000:03:00.0")
        self.assertRegex(lines[1], r"^\d{4}-\d\d-\d\dT[\d:.]+Z  .*GPU \d")

    def test_a_recorder_started_later_is_picked_up(self):
        seen = {"gone": 0, "devices": [], "readings": 0}
        client = WatchClient(
            self.bus.connect(self),
            on_gone=lambda: seen.__setitem__("gone", seen["gone"] + 1),
            on_devices=lambda d: seen.__setitem__("devices", [x["id"] for x in d]),
            on_readings=lambda _t, r: seen.__setitem__("readings", seen["readings"] + 1))
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: seen["gone"] == 1))
        self.assertFalse(client.running)
        ctx, service = self.serve()
        self.assertTrue(pump_until(lambda: seen["devices"]))
        self.assertIn("cpu", seen["devices"])
        self.assertTrue(pump_until(lambda: service.subscribers))
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: seen["readings"]))
        self.assertTrue(client.running)
        service.stop()                                   # the recorder stops
        self.assertTrue(pump_until(lambda: seen["gone"] == 2))

    def test_a_recorder_older_than_the_protocol_is_read_in_its_old_form(self):
        class Old(MetricsService):
            def _method_call(self, connection, sender, path, iface, method, params, invocation):
                if method in ("Describe", "Listen"):
                    invocation.return_dbus_error("org.freedesktop.DBus.Error.UnknownMethod",
                                                 method)
                else:
                    super()._method_call(connection, sender, path, iface, method, params,
                                         invocation)
        ctx, service = self.serve(Old)
        seen = {"devices": [], "readings": {}}
        client = WatchClient(self.bus.connect(self),
                             on_devices=lambda d: seen.__setitem__("devices", [x["id"] for x in d]),
                             on_readings=lambda _t, r: seen.__setitem__("readings", r))
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: seen["devices"]))
        self.assertTrue(client.old_form)
        self.assertTrue(pump_until(lambda: service.subscribers))
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: seen["readings"]))
        self.assertTrue(all(isinstance(r, Reading) for r in seen["readings"].values()))

    def test_gpu_use_adds_up_each_gpu(self):
        message = {"devices": {"gpu-a": {"processes": {"7": 60.0, "8": 5.0}},
                               "gpu-b": {"processes": {"7": 70.0}},
                               "cpu": {"usage": 3.0}}}
        self.assertEqual(gpu_use(message), {7: 100.0, 8: 5.0})

    def test_watch_loads_no_device_modules(self):
        code = ("import sys; import proccoli.metrics, proccoli.watch.terminal, "
                "proccoli.watch.client; "
                "print(sorted(m for m in sys.modules if m.startswith(('proccoli.devices', "
                "'proccoli.gpu', 'proccoli.metrics_service', 'proccoli.core.history'))))")
        out = subprocess.run([sys.executable, "-c", code], env={**os.environ, "PYTHONPATH": with_app_library(SRC)},
                             capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(out, "[]")


class CommandLineTest(unittest.TestCase):
    def tty(self, is_tty):
        return SimpleNamespace(isatty=lambda: is_tty)

    def test_plain_output_when_not_a_terminal(self):
        args = metrics.parse_args(["--watch"])
        self.assertEqual(metrics.watch_mode(args, self.tty(True), self.tty(True)), "screen")
        self.assertEqual(metrics.watch_mode(args, self.tty(True), self.tty(False)), "plain")
        self.assertEqual(metrics.watch_mode(args, self.tty(False), self.tty(True)), "plain")
        plain = metrics.parse_args(["--watch", "--plain"])
        self.assertEqual(metrics.watch_mode(plain, self.tty(True), self.tty(True)), "plain")

    def test_log_lines_default_and_range(self):
        self.assertEqual(metrics.parse_args(["--watch"]).log_lines, 1000)
        self.assertEqual(metrics.parse_args(["--watch", "--log-lines", "50"]).log_lines, 50)
        for bad in ("9", "100001", "many"):
            with self.assertRaises(argparse.ArgumentTypeError):
                metrics.log_lines(bad)


# -- the state ----------------------------------------------------------------------

class StateTest(unittest.TestCase):
    def test_log_lines_are_capped(self):
        state = WatchState(log_lines=10)
        state.add_log_lines(("proccoli", f"line {n}") for n in range(25))
        self.assertEqual(len(state.logs), 10)
        self.assertEqual(state.logs[0], ("proccoli", "line 15"))

    def test_sort_and_filter_processes(self):
        state = WatchState()
        state.set_processes([row("bash", 3, cpu=1), row("Firefox", 1, cpu=30),
                             row("firewalld", 2, cpu=5, memory=900)])
        self.assertEqual([r.pid for r in state.shown_processes()], [1, 2, 3])   # CPU, most first
        state.show_tab("processes")
        state.handle_key("s")                       # memory
        self.assertEqual(state.sort, "memory")
        self.assertEqual(state.shown_processes()[0].pid, 2)
        state.handle_key("S")
        self.assertFalse(state.descending)
        for key in ("/", "f", "I", "r", "enter"):
            state.handle_key(key)
        self.assertEqual(state.filter, "fIr")
        self.assertEqual({r.pid for r in state.shown_processes()}, {1, 2})  # any case
        state.handle_key("esc")
        self.assertEqual(state.filter, "")
        while state.sort != "name":
            state.handle_key("s")
        self.assertFalse(state.descending)          # names from A
        self.assertEqual([r.name for r in state.shown_processes()],
                         ["bash", "Firefox", "firewalld"])

    def test_typing_a_filter_doesnt_switch_tabs_or_quit(self):
        state = WatchState()
        state.show_tab("processes")
        state.handle_key("/")
        for key in ("q", "1", "s"):
            self.assertTrue(state.handle_key(key))
        self.assertEqual((state.tab, state.filter, state.sort), ("processes", "q1s", "cpu"))
        state.handle_key("backspace")
        self.assertEqual(state.filter, "q1")

    def test_tab_keys_switch_tabs(self):
        state = WatchState()
        state.handle_key("tab")
        self.assertEqual(state.tab, "processes")
        state.handle_key("tab")
        state.handle_key("tab")
        self.assertEqual(state.tab, "overview")
        state.handle_key("btab")
        self.assertEqual(state.tab, "logs")
        state.handle_key("2")
        self.assertEqual(state.tab, "processes")
        self.assertFalse(state.handle_key("q"))
        self.assertFalse(state.handle_key("ctrl-c"))

    def test_scrolling_stops_at_the_ends(self):
        state = WatchState()
        state.set_processes(row(f"p{n}", n) for n in range(30))
        state.show_tab("processes")
        state.view_height = 10
        state.handle_key("up")
        self.assertEqual(state.scroll["processes"], 0)
        state.handle_key("pgdn")
        self.assertEqual(state.scroll["processes"], 9)
        for _ in range(5):
            state.handle_key("pgdn")
        self.assertEqual(state.scroll["processes"], 20)
        state.handle_key("down")
        self.assertEqual(state.scroll["processes"], 20)
        state.handle_key("home")
        self.assertEqual(state.scroll["processes"], 0)

    def test_scrolling_back_pauses_the_logs_and_the_end_follows(self):
        state = WatchState(log_lines=50)
        state.add_log_lines(("proccoli", str(n)) for n in range(30))
        state.show_tab("logs")
        state.view_height = 10
        self.assertEqual(state.log_offset(), 20)
        state.handle_key("up")
        self.assertFalse(state.following)
        self.assertEqual(state.log_offset(), 19)
        state.add_log_lines([("proccoli", "new")])
        self.assertEqual(state.log_offset(), 19)       # still, while paused
        state.handle_key("end")
        self.assertTrue(state.following)
        state.handle_key("f")
        self.assertFalse(state.following)
        state.handle_key("f")
        self.assertTrue(state.following)

    def test_a_paused_view_stays_on_its_lines_as_old_ones_drop(self):
        state = WatchState(log_lines=20)
        state.add_log_lines(("p", str(n)) for n in range(20))
        state.show_tab("logs")
        state.view_height = 5
        state.handle_key("home")
        state.handle_key("pgdn")                       # line "4" at the top
        top = state.logs[state.log_offset()]
        state.add_log_lines(("p", "x") for _ in range(3))
        self.assertEqual(state.logs[state.log_offset()], top)

    def test_a_removed_device_loses_its_reading(self):
        state = WatchState()
        state.set_devices([{"id": "cpu"}, {"id": "net"}])
        state.set_readings({"cpu": Snapshot(1.0), "net": Snapshot(1.0)})
        state.remove_device("net")
        self.assertEqual(list(state.readings), ["cpu"])
        state.add_device({"id": "net"})
        self.assertEqual([d["id"] for d in state.devices], ["cpu", "net"])
        state.recorder_gone()
        self.assertEqual((state.running, state.devices, state.readings), (False, [], {}))

    def test_rows_from_the_process_monitor(self):
        from test_processes import add_proc
        root = FakeRoot(self, {"/proc/stat": "cpu 1 1 1 1\ncpu0 1\nbtime 1000000\n"})
        add_proc(root, 5, "bash")
        monitor = ProcessMonitor(root.sysroot, Settings.for_tests(), FakeSystem())
        monitor.refresh(1.0)
        info = next(iter(monitor.processes.values()))
        plain = ProcessRow.from_info(info, {})
        self.assertEqual((plain.pid, plain.name, plain.gpu), (info.pid, info.name, None))
        self.assertEqual(ProcessRow.from_info(info, {info.pid: 12.0}).gpu, 12.0)
        self.assertEqual(ProcessRow.from_info(info, {info.pid + 1: 1.0}).gpu, None)


# -- the logs -----------------------------------------------------------------------

class LogFollowerTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.log = self.dir / "proccoli.log"
        self.follower = LogFollower({"proccoli": self.log})
        self.addCleanup(self.follower.stop)

    def write(self, text, path=None):
        with open(path or self.log, "a", encoding="utf-8") as f:
            f.write(text)

    def test_only_lines_after_start_are_shown(self):
        self.write("old one\nold two\n")
        self.follower.start()
        self.assertEqual(self.follower.poll(), [])
        self.write("new one\nhalf")
        self.assertEqual(self.follower.poll(), [("proccoli", "new one")])
        self.write(" done\n")
        self.assertEqual(self.follower.poll(), [("proccoli", "half done")])

    def test_a_rotated_log_is_followed(self):
        self.write("before\n")
        self.follower.start()
        self.write("last of the old\n")
        self.log.rename(self.dir / "proccoli.log.1")          # as RotatingFileHandler does
        self.write("first of the new\n")
        self.assertEqual(self.follower.poll(), [("proccoli", "last of the old"),
                                                ("proccoli", "first of the new")])
        self.write("second\n")
        self.assertEqual(self.follower.poll(), [("proccoli", "second")])

    def test_a_missing_log_is_waited_for(self):
        self.follower.start()
        self.assertEqual(self.follower.poll(), [])
        self.write("its first line\n")
        self.assertEqual(self.follower.poll(), [("proccoli", "its first line")])

    def test_a_log_that_cant_be_opened_is_skipped(self):
        def refuse(_path):
            raise PermissionError("no")
        self.write("x\n")
        follower = LogFollower({"proccoli": self.log}, opener=refuse)
        follower.start()
        self.write("y\n")
        self.assertEqual(follower.poll(), [])

    def test_each_program_is_tagged_and_bad_bytes_dont_stop_it(self):
        gui = self.dir / "proccoli-gui.log"
        follower = LogFollower({"proccoli": self.log, "proccoli-gui": gui})
        self.addCleanup(follower.stop)
        follower.start()
        self.write("a\n")
        with open(gui, "ab") as f:
            f.write(b"caf\xe9\n")
        self.assertEqual(follower.poll(), [("proccoli", "a"), ("proccoli-gui", "caf�")])

    def test_the_two_log_files(self):
        files = log_files({"XDG_STATE_HOME": "/s"})
        self.assertEqual({k: str(v) for k, v in files.items()},
                         {"proccoli": "/s/proccoli/proccoli.log",
                          "proccoli-gui": "/s/proccoli/proccoli-gui.log"})


# -- the screen ---------------------------------------------------------------------

def running(*devices, readings=None):
    state = WatchState()
    state.set_devices(devices)
    state.set_readings(readings or {})
    return state


MEMORY = {"id": "memory", "name": "Memory", "description": "16 GB DDR4"}
NET = {"id": "net-eno1", "name": "Ethernet Connection", "description": "eno1"}


class JournalTest(unittest.TestCase):
    """systemd's lines about the recorder's service."""

    STOPPED = {"__REALTIME_TIMESTAMP": "1795894002735238", "PRIORITY": "6",
               "SYSLOG_IDENTIFIER": "systemd",
               "MESSAGE": "Stopped proccoli.service - Proccoli: record the history."}

    def test_an_entry_reads_like_a_log_file_line(self):
        self.assertEqual(journal_line(self.STOPPED),
                         "2026-11-28T19:26:42.735Z INFO Stopped proccoli.service - "
                         "Proccoli: record the history.")
        failed = dict(self.STOPPED, PRIORITY="4",
                      MESSAGE="proccoli.service: Failed with result 'exit-code'.")
        self.assertIn(" WARNING proccoli.service: Failed", journal_line(failed))
        self.assertIn(" ERROR ", journal_line(dict(self.STOPPED, PRIORITY="3")))
        as_bytes = dict(self.STOPPED, MESSAGE=list(b"caf\xc3\xa9 \xff"))
        self.assertTrue(journal_line(as_bytes).endswith("café \ufffd"))
        self.assertIsNone(journal_line(dict(self.STOPPED, MESSAGE="")))
        self.assertIsNone(journal_line("not an entry"))
        self.assertIn(" INFO ", journal_line(dict(self.STOPPED, PRIORITY="x")))

    def test_only_systemd_s_own_lines_for_the_unit_recent_then_new(self):
        self.assertIn("--unit=proccoli.service", ARGV)
        self.assertIn("SYSLOG_IDENTIFIER=systemd", ARGV)
        self.assertIn("--follow", ARGV)
        self.assertIn("--lines=10", ARGV)

    def test_followed_through_the_system_s_stream_reader(self):
        system = FakeSystem()
        system.programs["journalctl"] = "/usr/bin/journalctl"
        got = []
        journal = JournalFollower(system)
        self.assertTrue(journal.available)
        journal.start(got.extend)
        reader = system.readers[0]
        self.assertEqual(reader.started, (ARGV, False))
        reader.feed(self.STOPPED)
        reader.feed({"MESSAGE": ""})                      # nothing to show
        self.assertEqual([p for p, _ in got], ["systemd"])
        journal.stop()
        self.assertTrue(reader.stopped)
        reader.feed(self.STOPPED)                         # after stop: not followed
        self.assertEqual(len(got), 1)

    def test_no_journalctl_no_lines_and_the_tab_says_so(self):
        system = FakeSystem()
        journal = JournalFollower(system)
        self.assertFalse(journal.available)
        journal.start(lambda _l: self.fail("no lines"))
        self.assertEqual(system.readers, [])
        journal.stop()
        state = WatchState()
        state.tab = "logs"
        state.journal = False
        header = "".join(t for t, _ in R.render(state, 120, 10)[1])
        self.assertIn("no systemd lines (no journalctl)", header)


class RenderTest(unittest.TestCase):
    def test_fit_and_bar(self):
        self.assertEqual(R.fit("Firefox", 4), "Fir…")
        self.assertEqual(R.fit("abc", 3), "abc")
        self.assertEqual(R.fit("abc", 0), "")
        self.assertEqual(R.bar(50, 10), ("━" * 5, " " * 5))   # a thin line on blank
        self.assertEqual(R.bar(120, 4), ("━" * 4, ""))
        self.assertEqual(R.bar(-3, 4), ("", " " * 4))

    def test_overview_bar_widths(self):
        snap = Reading(25.0, "25 %", "4 GB / 16 GB")
        for width in (40, 60, 200):
            state = running(MEMORY, readings={"memory": snap})
            meter = screen(state, width, 10)[2]
            inside = meter[meter.index("│") + 1:meter.rindex("│")]
            self.assertLessEqual(len(inside) + 2, R.MAX_BAR)
            self.assertEqual(inside.count("━"), round(len(inside) / 4))
            self.assertEqual(inside.strip(" ━"), "")             # line, then blank
            self.assertIn("25 %", meter)
            self.assertIn("4 GB / 16 GB", meter)
            self.assertLessEqual(len(meter), width)
        narrow = screen(running(MEMORY, readings={"memory": snap}), 24, 10)[2]
        self.assertEqual(narrow, "  25 %  4 GB / 16 GB")         # no room: no bar

    def test_a_network_device_has_no_bar(self):
        snap = Reading(None, "", "↓ 1 kB/s · ↑ 0 B/s")
        body = screen(running(NET, readings={"net-eno1": snap}), 80, 10)
        self.assertFalse(any("━" in line or "│" in line for line in body))
        self.assertIn("Ethernet Connection  eno1", body)
        self.assertIn("  ↓ 1 kB/s · ↑ 0 B/s", body)

    def test_a_device_without_a_reading_or_that_failed(self):
        failed = {"id": "gpu", "name": "GPU", "failed": {"message": "Can't read the GPU"}}
        body = screen(running(MEMORY, failed))
        self.assertIn("  Waiting for the first reading…", body)
        self.assertIn("  Can't read the GPU", body)

    def test_the_overview_scrolls_by_lines(self):
        devices = [{"id": f"d{n}", "name": f"Device {n}"} for n in range(10)]
        state = running(*devices)
        body = screen(state, 80, 12)[1:-1]
        self.assertEqual(body[0], "Device 0")
        state.handle_key("end")
        body = screen(state, 80, 12)[1:-1]
        self.assertEqual(body[-2:], ["  Waiting for the first reading…", ""])
        self.assertEqual(state.scroll["overview"], 30 - 10)
        state.handle_key("home")
        self.assertEqual(screen(state, 80, 12)[1], "Device 0")

    def test_not_running_says_how_to_start_it(self):
        state = WatchState()
        self.assertIn("Looking for Proccoli's recorder…", screen(state))
        state.recorder_gone()
        body = screen(state)
        self.assertIn("Proccoli's recorder isn't running.", body)
        self.assertIn("Start it with: systemctl --user start proccoli", body)

    def test_columns_drop_on_a_narrow_terminal(self):
        state = WatchState()
        state.set_processes([row("bash", 1, cpu=2.0, memory=3_000_000)])
        state.show_tab("processes")
        wide = screen(state, 120)[1]
        for title in ("Name", "CPU", "Memory", "PID", "User"):
            self.assertIn(title, wide)
        self.assertNotIn("GPU", wide)                  # no GPU reports per-process use
        narrow = screen(state, 32)[1]
        self.assertIn("CPU", narrow)
        self.assertIn("Memory", narrow)
        self.assertNotIn("User", narrow)
        self.assertNotIn("PID", narrow)
        state.set_processes([row("bash", 1, gpu=3.0)])
        self.assertIn("GPU", screen(state, 120)[1])

    def test_names_are_cut_with_an_ellipsis(self):
        state = WatchState()
        state.set_processes([row("a-very-long-process-name-indeed", 1)])
        state.show_tab("processes")
        line = screen(state, 40)[2]
        self.assertTrue(line.startswith("a-very-long"))
        self.assertIn("…", line)
        self.assertEqual(len(line), 40)

    def test_the_sort_column_is_marked_and_the_filter_shown(self):
        state = WatchState()
        state.set_processes([row("bash", 1)])
        state.show_tab("processes")
        self.assertIn("CPU ▼", screen(state)[1])
        state.handle_key("/")
        state.handle_key("z")
        self.assertIn("Filter: z", screen(state)[-1])
        self.assertIn("No process names contain “z”.", screen(state))
        state.handle_key("enter")
        self.assertIn("filter: z", screen(state)[1])

    def test_logs_are_tagged_and_their_level_styled(self):
        state = WatchState(log_lines=10)
        state.add_log_lines([("proccoli", "2026-01-01T00:00:00Z WARNING x: slow"),
                             ("proccoli-gui", "2026-01-01T00:00:01Z ERROR y: broke")])
        state.show_tab("logs")
        lines = R.render(state, 100, 10)
        self.assertEqual(text(lines[1]), "Following new lines · 2 of the last 10 lines kept")
        self.assertTrue(text(lines[2]).startswith("proccoli      2026"))
        self.assertEqual(lines[2][1][1], "normal")         # its level says WARNING
        self.assertEqual(lines[3][1][1], "bold")
        self.assertIn("Nothing logged since this view started; new lines show here.",
                      screen(WatchState(), 100) + screen(_on_logs(WatchState()), 100))

    def test_every_size_fits(self):
        snap = Reading(50.0, "50 %", "d" * 300)
        state = running(MEMORY, NET, readings={"memory": snap})
        state.set_processes(row("x" * 200, n, user="u" * 50) for n in range(100))
        state.add_log_lines(("proccoli", "l" * 500) for _ in range(100))
        for tab in ("overview", "processes", "logs"):
            state.show_tab(tab)
            for width, height in ((1, 1), (5, 3), (20, 5), (80, 24), (300, 100)):
                lines = R.render(state, width, height)
                self.assertEqual(len(lines), height, (tab, width, height))
                for line in lines:
                    self.assertLessEqual(len(text(line)), width, (tab, width, height))
        self.assertEqual(R.render(state, 0, 10), [])


def _on_logs(state):
    state.show_tab("logs")
    return state


# -- the main loop ------------------------------------------------------------------

class FakeTerminal:
    def __init__(self, width=80, height=24):
        self.width, self.height = width, height
        self.frames = []
        self.pending = []
        self.input = self.resize = None

    def size(self):
        return self.width, self.height

    def draw(self, lines):
        self.frames.append([text(line) for line in lines])

    def keys(self):
        keys, self.pending = self.pending, []
        return keys

    def on_input(self, callback):
        self.input = callback

    def on_resize(self, callback):
        self.resize = callback

    def press(self, *keys):
        self.pending += keys
        self.input()


class FakeMonitor:
    def __init__(self):
        self.refreshes = []
        self.users = 0
        self.processes = {}

    def acquire(self):
        self.users += 1

    def release(self):
        self.users -= 1

    def refresh(self, now):
        self.refreshes.append(now)
        self.processes = {9: SimpleNamespace(name="bash", pid=9, user="user", cpu=1.0,
                                             memory=10)}


class FakeTimers:
    def __init__(self):
        self.timers = {}
        self.next = 0

    def add(self, ms, callback):
        self.next += 1
        self.timers[self.next] = (ms, callback)
        return self.next

    def remove(self, tid):
        del self.timers[tid]

    def fire(self, ms):
        for _ms, callback in [t for t in self.timers.values() if t[0] == ms]:
            callback()


class AppTest(unittest.TestCase):
    def app(self, **kw):
        self.terminal = FakeTerminal()
        self.monitor = FakeMonitor()
        self.timers = FakeTimers()
        self.quits = []
        self.state = WatchState()
        app = WatchApp(self.state, self.terminal, monitor=self.monitor,
                       interval_ms=2000, timeout_add=self.timers.add,
                       source_remove=self.timers.remove, quit=lambda: self.quits.append(1),
                       clock=iter(range(100, 1000)).__next__, **kw)
        app.start()
        self.addCleanup(app.stop)
        return app

    def test_processes_are_read_only_on_their_tab(self):
        self.app()
        self.assertEqual(self.monitor.refreshes, [])
        self.timers.fire(2000)
        self.assertEqual(self.monitor.refreshes, [])
        self.terminal.press("2")
        self.assertEqual(len(self.monitor.refreshes), 1)
        self.assertEqual(self.monitor.users, 1)
        self.assertIn("bash", "\n".join(self.terminal.frames[-1]))
        self.timers.fire(2000)
        self.assertEqual(len(self.monitor.refreshes), 2)
        self.terminal.press("3")
        self.assertEqual(self.monitor.users, 0)
        self.assertEqual(self.state.processes, [])        # nothing kept off its tab
        self.timers.fire(2000)
        self.assertEqual(len(self.monitor.refreshes), 2)
        self.assertEqual(self.timers.timers, {})

    def test_resize_redraws(self):
        self.app()
        self.terminal.width, self.terminal.height = 40, 10
        self.terminal.resize()
        frame = self.terminal.frames[-1]
        self.assertEqual(len(frame), 10)
        self.assertTrue(all(len(line) <= 40 for line in frame))

    def test_q_quits(self):
        self.app()
        self.terminal.press("q")
        self.assertEqual(self.quits, [1])

    def test_readings_draw_only_on_the_overview_and_logs_only_on_logs(self):
        client = SimpleNamespace(start=lambda: None, stop=lambda: None, gpu_use={9: 4.0})
        follower = SimpleNamespace(start=lambda: None, stop=lambda: None,
                                   poll=lambda: [("proccoli", "hello")])
        self.app(client=client, follower=follower)
        client.on_devices([MEMORY])
        frames = len(self.terminal.frames)
        client.on_readings(0, {"memory": Reading(10.0)})
        self.assertEqual(len(self.terminal.frames), frames + 1)
        self.timers.fire(1000)                      # a log line: kept, not drawn
        self.assertEqual(len(self.terminal.frames), frames + 1)
        self.terminal.press("2")
        self.assertIn("4.0 %", "\n".join(self.terminal.frames[-1]))   # its GPU use
        frames = len(self.terminal.frames)
        client.on_readings(0, {"memory": Reading(20.0)})
        self.assertEqual(len(self.terminal.frames), frames)
        self.terminal.press("3")
        self.assertIn("hello", "\n".join(self.terminal.frames[-1]))
        client.on_gone()
        self.terminal.press("1")
        self.assertIn("Proccoli's recorder isn't running.", self.terminal.frames[-1])

    def test_systemd_s_lines_join_the_logs(self):
        system = FakeSystem()
        system.programs["journalctl"] = "/usr/bin/journalctl"
        self.app(journal=JournalFollower(system))
        self.assertTrue(self.state.journal)
        self.terminal.press("3")
        system.readers[0].feed(JournalTest.STOPPED)
        frame = "\n".join(self.terminal.frames[-1])
        self.assertIn("systemd", frame)
        self.assertIn("Stopped proccoli.service", frame)


class TerminalTest(unittest.TestCase):
    def curses(self):
        return SimpleNamespace(A_DIM=1, A_BOLD=2, A_REVERSE=4, A_UNDERLINE=8, KEY_UP=1, KEY_DOWN=2, KEY_PPAGE=3,
                               KEY_NPAGE=4, KEY_HOME=5, KEY_END=6, KEY_BTAB=7,
                               KEY_BACKSPACE=8, KEY_ENTER=9, KEY_RESIZE=10)

    def test_no_colors_only_plain_attributes(self):
        attrs = attributes(self.curses())             # no color functions to call
        self.assertEqual(set(attrs), set(STYLES))
        self.assertEqual((attrs["normal"], attrs["tab-active"], attrs["header"]), (0, 4, 8))
        self.assertFalse(any("COLOR" in (a or "") for a in STYLES.values()))

    def test_key_names(self):
        c = self.curses()
        self.assertEqual([key_name(k, c) for k in ("\t", "\x1b", "\n", "\x7f", "q", "/")],
                         ["tab", "esc", "enter", "backspace", "q", "/"])
        self.assertEqual([key_name(k, c) for k in (1, 4, 7, 10, 999)],
                         ["up", "pgdn", "btab", "resize", None])


# -- a real session -----------------------------------------------------------------

@unittest.skipUnless(shutil.which("dbus-daemon"), "needs dbus-daemon")
class PtySessionTest(unittest.TestCase):
    """``proccoli --watch`` in a pseudo-terminal against a private bus with
    no recorder on it: it says so, shows the processes, and quits on q."""

    def test_a_session_in_a_pty(self):
        import pty
        bus = PrivateBus()
        self.addCleanup(bus.stop)
        state = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, state)
        env = {**os.environ, "PYTHONPATH": with_app_library(SRC), "DBUS_SESSION_BUS_ADDRESS": bus.address,
               "GSETTINGS_BACKEND": "memory", "XDG_STATE_HOME": state,
               "TERM": "xterm-256color", "COLUMNS": "100", "LINES": "30"}
        master, slave = pty.openpty()
        proc = subprocess.Popen([sys.executable, "-m", "proccoli.metrics", "--watch"],
                                stdin=slave, stdout=slave, stderr=slave, env=env,
                                close_fds=True, start_new_session=True)
        os.close(slave)
        self.addCleanup(os.close, master)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        out = io.BytesIO()

        def read_until(needle, timeout=15.0):
            end = time.monotonic() + timeout
            while time.monotonic() < end:
                ready, _w, _x = select.select([master], [], [], 0.1)
                if ready:
                    try:
                        out.write(os.read(master, 65536))
                    except OSError:
                        break
                if needle in out.getvalue():
                    return True
            return needle in out.getvalue()

        self.assertTrue(read_until("isn't running".encode()), out.getvalue()[-2000:])
        os.write(master, b"2")
        self.assertTrue(read_until("Memory".encode()), out.getvalue()[-2000:])
        os.write(master, b"q")
        self.assertEqual(proc.wait(10), 0)


if __name__ == "__main__":
    unittest.main()

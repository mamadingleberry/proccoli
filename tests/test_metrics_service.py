"""the collector serves every reading over D-Bus.
The snapshot codec, and the service on a private bus (``Gio.TestDBus``),
with a client the way the window will be one. No display needed."""

import json
import os
import shutil
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from gi.repository import Gio, GLib  # noqa: E402

from helpers import FIXTURES, LAPTOP, RENOIR, FakeSystem, PrivateBusTest  # noqa: E402
from helpers import pump_until as pump  # noqa: E402
from proccoli import metrics  # noqa: E402
from proccoli.context import build_metrics_context  # noqa: E402
from proccoli.core import pciids  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402
from mamadingleberry_app.core.sysroot import SysRoot  # noqa: E402
from mamadingleberry_app.core.ticker import Ticker  # noqa: E402
from proccoli.devices import snapshot_codec  # noqa: E402
from proccoli.devices.cpu import CpuSnapshot  # noqa: E402
from proccoli.gpu.amdgpu.backend import demo_sample  # noqa: E402
from proccoli.protocol import messages  # noqa: E402
from proccoli.metrics_service import (BUS_NAME, INTERFACE, OBJECT_PATH,  # noqa: E402
                                      MetricsService)


def collector_context(test, root=LAPTOP):
    timers = []
    ticker = Ticker(timeout_add=lambda ms, cb: timers.append(cb) or len(timers),
                    source_remove=lambda _s: None, clock=iter(range(100, 10_000)).__next__)
    ctx = build_metrics_context(metrics.metrics_settings(Settings.for_tests()),
                                system=FakeSystem(), sysroot=SysRoot(root),
                                pci=pciids.load(os.path.join(FIXTURES, "pci", "pci.ids")),
                                connection_name=None, ticker=ticker)
    test.addCleanup(ctx.stop)
    return ctx


class RecorderBusTest(PrivateBusTest):
    """A private bus, and ``serve()``: a recorder on it reading the Renoir
    fixture."""

    def serve(self, service_class=MetricsService):
        ctx = collector_context(self, RENOIR)
        ctx.start()
        service = service_class(ctx.devices, ctx.ticker, settings=ctx.settings)
        service.start(self.bus.connect(self))
        self.addCleanup(service.stop)
        return ctx, service


class CodecTest(unittest.TestCase):
    def test_every_snapshot_of_two_fixture_machines_round_trips(self):
        seen = set()
        for root in (LAPTOP, RENOIR):
            ctx = collector_context(self, root)
            ctx.devices.start()
            ctx.devices.refresh(1.0)
            ctx.devices.refresh(2.0)
            for monitor in ctx.devices.monitors():
                snap = monitor.latest
                if snap is None:
                    continue
                back = snapshot_codec.loads(snapshot_codec.dumps(snap))
                self.assertEqual(type(back), type(snap), monitor.info.id)
                self.assertEqual(back, snap, monitor.info.id)
                seen.add(type(snap).__name__)
        self.assertTrue({"CpuSnapshot", "MemorySnapshot", "GpuSnapshot"} <= seen, seen)

    def test_detail_samples_and_none(self):
        sample = demo_sample(12.0)
        self.assertEqual(snapshot_codec.loads(snapshot_codec.dumps(sample)), sample)
        snap = CpuSnapshot(1.0, usage=None, per_thread=[1.0, None], temperature_c=float("nan"))
        back = snapshot_codec.loads(snapshot_codec.dumps(snap))
        self.assertEqual(back.per_thread, [1.0, None])
        self.assertIsNone(back.temperature_c)             # NaN isn't JSON: none

    def test_only_known_types_are_built(self):
        data = {"__type__": "Popen", "args": ["rm", "-rf", "/"]}
        self.assertEqual(snapshot_codec.decode(data), {"args": ["rm", "-rf", "/"]})

    def test_newer_and_older_collectors(self):
        data = snapshot_codec.encode(CpuSnapshot(1.0, usage=5.0))
        data["from_the_future"] = 1                        # dropped
        del data["frequency_hz"]                           # defaulted
        back = snapshot_codec.decode(data)
        self.assertEqual((back.usage, back.frequency_hz), (5.0, None))


@unittest.skipUnless(shutil.which("dbus-daemon"), "no dbus-daemon")
class ServiceTest(unittest.TestCase):
    """On a private bus of its own (a dbus-daemon reached by address), so
    the process's session bus, which GTK applications in other tests use,
    is never touched (Gio.TestDBus would replace it for the whole run)."""

    @classmethod
    def setUpClass(cls):
        from helpers import PrivateBus
        cls.bus = PrivateBus()                 # nothing can be auto-started on it
        cls.address = cls.bus.address

    @classmethod
    def tearDownClass(cls):
        cls.bus.stop()

    def connect(self):
        conn = Gio.DBusConnection.new_for_address_sync(
            self.address,
            Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
            | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION, None, None)
        self.addCleanup(lambda: conn.is_closed() or conn.close_sync(None))
        return conn

    def setUp(self):
        self.ctx = collector_context(self, RENOIR)
        self.ctx.start()
        self.service = MetricsService(self.ctx.devices, self.ctx.ticker, settings=self.ctx.settings)
        self.service.start(self.connect())
        self.addCleanup(self.service.stop)
        self.client = self.connect()
        self.assertTrue(pump(lambda: self.owner() is not None))

    def owner(self):
        try:
            reply = self.client.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                          "org.freedesktop.DBus", "GetNameOwner",
                                          GLib.Variant("(s)", (BUS_NAME,)), None,
                                          Gio.DBusCallFlags.NONE, 1000, None)
            return reply.unpack()[0]          # (the bus daemon answers: no deadlock)
        except GLib.Error:
            return None

    def call(self, method, conn=None):
        """Asynchronously: the service answers from this same main loop."""
        conn = conn or self.client
        box = []
        conn.call(BUS_NAME, OBJECT_PATH, INTERFACE, method, None, None,
                  Gio.DBusCallFlags.NONE, 2000, None,
                  lambda c, res: box.append(c.call_finish(res)))
        self.assertTrue(pump(lambda: box), method)
        reply = box[0]
        return reply.unpack()[0] if reply is not None and reply.n_children() else None

    def readings(self, conn=None):
        """The readings messages ``conn`` receives."""
        got = []

        def message(*a):
            data = json.loads(a[5].unpack()[0])
            if data.get("type") == "readings":
                got.append(data)
        (conn or self.client).signal_subscribe(
            BUS_NAME, INTERFACE, "Message", OBJECT_PATH, None, Gio.DBusSignalFlags.NONE,
            message)
        return got

    def described(self):
        """``Describe``'s devices, each as ``Monitor.describe`` said it."""
        from proccoli.devices.remote_monitors import described_of
        return [described_of(d) for d in json.loads(self.call("Describe"))["devices"]]

    def test_devices(self):
        devices = self.described()
        ids = [d["id"] for d in devices]
        self.assertIn("cpu", ids)
        gpu = next(d for d in devices if d["kind"] == "gpu")
        self.assertEqual(gpu["name"], "GPU")
        self.assertIn("Driver Used", gpu["properties"])            # as the page lists them
        self.assertIn("Detailed Statistics", gpu["described"])     # as the history keeps them

    def test_readings_only_while_subscribed(self):
        got = self.readings()
        self.ctx.ticker.tick_now()
        pump(lambda: False, 0.2)
        self.assertEqual(got, [])                          # nobody subscribed
        self.assertEqual(self.service.sent, 0)
        self.call("Listen")
        for _ in range(2):
            self.ctx.ticker.tick_now()
        self.assertTrue(pump(lambda: len(got) == 2))
        self.assertGreater(got[-1]["time"], 1_700_000_000_000)
        payload = got[-1]["devices"]
        # (The Renoir fixture is the GPU's files only: the processor and
        # memory have nothing to read, so the GPU is the one reading.)
        self.assertEqual(list(payload), ["gpu-0000:03:00.0"])
        self.assertIsNotNone(payload["gpu-0000:03:00.0"]["usage"])
        gpu = payload["gpu-0000:03:00.0"][messages.INTERNAL_GPU]
        self.assertEqual(gpu["detail_state"], "RUNNING")
        self.assertEqual(gpu["detail_source"], "amdgpu")
        self.assertEqual(snapshot_codec.decode(gpu["detail_sample"]).__class__.__name__,
                         "AmdgpuSample")
        self.call("Unsubscribe")
        self.ctx.ticker.tick_now()
        pump(lambda: False, 0.2)
        self.assertEqual(len(got), 2)

    def test_a_client_that_leaves_is_forgotten(self):
        other = self.connect()
        self.call("Listen", other)
        self.assertTrue(pump(lambda: len(self.service.subscribers) == 1))
        other.close_sync(None)
        self.assertTrue(pump(lambda: len(self.service.subscribers) == 0))

    def test_gpu_devices_carry_what_the_window_needs(self):
        from proccoli.gpu.info import GpuInfo, GpuVendor
        gpu = next(d for d in self.described() if d["kind"] == "gpu")["gpu"]
        info = snapshot_codec.decode(gpu["info"])
        self.assertIsInstance(info, GpuInfo)
        self.assertEqual(info.vendor, GpuVendor.AMD)
        self.assertEqual(gpu["detail_source"], "amdgpu")
        self.assertIn("amdgpu", gpu["plan_explain"])
        self.assertFalse(gpu["needs_elevation"])

    def test_the_collector_follows_turning_details_off(self):
        gpu = self.ctx.devices.monitor("gpu-0000:03:00.0")
        self.assertEqual(gpu.detail_state.name, "RUNNING")
        self.ctx.settings.set("gpu-details-disabled", ["0000:03:00.0"])     # from the window
        self.assertEqual(gpu.detail_state.name, "OFF")
        self.ctx.settings.set("gpu-details-disabled", [])
        self.assertIn(gpu.detail_state.name, ("STARTING", "RUNNING"))

    def attach(self, device_id, fd):
        fds = Gio.UnixFDList.new()
        fds.append(fd)
        box = []
        self.client.call_with_unix_fd_list(
            BUS_NAME, OBJECT_PATH, INTERFACE, "AttachDetail",
            GLib.Variant("(sh)", (device_id, 0)), GLib.VariantType.new("(b)"),
            Gio.DBusCallFlags.NONE, 2000, fds, None,
            lambda c, res: box.append(c.call_with_unix_fd_list_finish(res)[0]))
        self.assertTrue(pump(lambda: box))
        return box[0].unpack()[0]

    def test_a_stream_the_window_started_reaches_the_gpu(self):
        """The window asks for the password and starts the detail source;
        its output comes here as a file descriptor, to be recorded."""
        gpu = self.ctx.devices.monitor("gpu-0000:03:00.0")
        got = []

        def attach_detail(fd):
            got.append(os.read(fd, 100))
            os.close(fd)
            return True
        gpu.attach_detail = attach_detail
        read, write = os.pipe()
        os.write(write, b'{"engines": {}}')
        os.close(write)
        self.assertTrue(self.attach("gpu-0000:03:00.0", read))
        os.close(read)                                  # the sender's copy
        self.assertEqual(got, [b'{"engines": {}}'])

    def test_on_the_system_bus_only_root_attaches_a_stream(self):
        """The machine recorder takes detail streams from root only: any
        group member could otherwise feed it readings everyone sees."""
        if os.geteuid() == 0:
            self.skipTest("runs as root")
        self.service.unicast = True                  # as when it serves the system bus
        gpu = self.ctx.devices.monitor("gpu-0000:03:00.0")
        got = []
        gpu.attach_detail = lambda fd: got.append(fd) or True
        read, write = os.pipe()
        os.close(write)
        with self.assertLogs("proccoli.metrics_service", "WARNING"):
            self.assertFalse(self.attach("gpu-0000:03:00.0", read))
        os.close(read)
        self.assertEqual(got, [])

    def test_a_stream_for_a_device_that_takes_none(self):
        read, write = os.pipe()
        self.addCleanup(os.close, write)
        self.assertFalse(self.attach("cpu", read))       # not a GPU
        self.assertFalse(self.attach("gpu-0000:03:00.0", read))   # amdgpu needs no rights
        os.close(read)

    def test_subscribing_writes_out_the_buffered_readings(self):
        # a window fills its graphs from the history as it connects;
        # the collector's last seconds must be in it by then.
        import tempfile
        from pathlib import Path
        from proccoli.core.history_db import HistoryDb
        from proccoli.core.history_store import HistoryStore
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "history.sqlite3"
        clock = [1_795_600_000.0]
        store = HistoryStore(self.ctx.devices, self.ctx.settings, path, "9.9",
                             lambda: clock[0])
        self.addCleanup(store.shutdown)
        self.service.store = store
        for _ in range(3):                                # under the 10 s commit
            self.ctx.ticker.tick_now()
            clock[0] += 1
        self.assertGreater(len(store._buffer), 0)
        self.call("Listen")
        self.assertEqual(store._buffer, [])
        db = HistoryDb(path, readonly=True)
        self.addCleanup(db.close)
        self.assertEqual(db.count("d_gpu_0000_03_00_0"), 3)

    def test_flush_writes_out_the_buffered_readings(self):
        # a window about to refill its graphs (a new time range) asks first.
        import tempfile
        from pathlib import Path
        from proccoli.core.history_db import HistoryDb
        from proccoli.core.history_store import HistoryStore
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "history.sqlite3"
        clock = [1_795_600_000.0]
        store = HistoryStore(self.ctx.devices, self.ctx.settings, path, "9.9",
                             lambda: clock[0])
        self.addCleanup(store.shutdown)
        self.service.store = store
        self.call("Listen")
        for _ in range(4):
            self.ctx.ticker.tick_now()
            clock[0] += 1
        self.assertGreater(len(store._buffer), 0)
        self.assertIsNone(self.call("Flush"))
        self.assertEqual(store._buffer, [])
        db = HistoryDb(path, readonly=True)
        self.addCleanup(db.close)
        self.assertEqual(db.count("d_gpu_0000_03_00_0"), 4)

    def test_flush_without_a_history_answers(self):
        self.assertIsNone(self.call("Flush"))

    def test_status(self):
        status = json.loads(self.call("Status"))
        self.assertEqual(status["update_interval_ms"], 1000)
        self.assertEqual(status["devices"], 3)             # the Renoir fixture
        self.assertEqual(status["subscribers"], 0)

    def test_a_second_service_hands_over_to_the_first(self):
        first = self.owner()
        lost = []
        second_ctx = collector_context(self, RENOIR)
        second = MetricsService(second_ctx.devices, second_ctx.ticker,
                                on_superseded=lost.append)
        second.start(self.connect())
        self.addCleanup(second.stop)
        self.assertTrue(pump(lambda: lost))
        self.assertEqual(lost, [os.getpid()])        # both connections are this process's
        self.assertEqual(self.owner(), first)        # the first keeps serving
        self.assertIn("cpu", [d["id"] for d in self.described()])

    def test_a_second_recorder_leaves(self):
        """``run`` returns (its own status) once it finds the readings served,
        writes out and frees the history, and says why."""
        import tempfile
        from pathlib import Path
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "history.sqlite3"
        ctx = collector_context(self, RENOIR)
        loop = GLib.MainLoop()
        timed_out = []
        GLib.timeout_add(5000, lambda: timed_out.append(1) or loop.quit())
        with self.assertLogs("proccoli.metrics", "INFO") as logs:
            code = metrics.run(ctx, path, loop=loop, signals=lambda *_a: None,
                               bus=self.connect(), interactive=True)
        self.assertEqual(code, metrics.EXIT_SUPERSEDED)
        self.assertEqual(timed_out, [])
        text = "\n".join(logs.output)
        self.assertIn("another recorder serves the readings", text)
        self.assertIn("the window is proccoli-gui", text)
        self.assertIsNotNone(self.owner())          # the first still serves

    def test_on_the_system_bus_readings_go_to_subscribers_only(self):
        self.service.unicast = True                  # as when it serves the system bus
        outsider = self.connect()
        theirs, mine = self.readings(outsider), self.readings()
        self.call("Listen")
        self.ctx.ticker.tick_now()
        self.assertTrue(pump(lambda: mine))
        pump(lambda: False, 0.2)
        self.assertEqual(theirs, [])                 # never subscribed: nothing reaches it
        self.call("Listen", outsider)
        self.ctx.ticker.tick_now()
        self.assertTrue(pump(lambda: theirs))

    def test_on_the_system_bus_readers_and_retries_are_limited(self):
        from unittest import mock
        import proccoli.metrics_service as service_module
        self.service.unicast = True
        outsider = self.connect()
        with mock.patch.object(service_module, "MAX_SUBSCRIBERS", 1):
            self.call("Listen")
            box = []
            outsider.call(BUS_NAME, OBJECT_PATH, INTERFACE, "Listen", None, None,
                          Gio.DBusCallFlags.NONE, 2000, None,
                          lambda c, res: box.append(self._error(c, res)))
            self.assertTrue(pump(lambda: box))
            self.assertIn("LimitsExceeded", box[0])
        retried = []
        self.ctx.devices.retry = lambda device_id: retried.append(device_id) or True
        for _ in range(3):
            self.call_with("Retry", GLib.Variant("(s)", ("cpu",)))
        self.assertEqual(retried, ["cpu"])                 # once per interval

    @staticmethod
    def _error(conn, res):
        try:
            conn.call_finish(res)
            return ""
        except GLib.Error as exc:
            return exc.message + " " + str(exc.domain)

    def call_with(self, method, params):
        box = []
        self.client.call(BUS_NAME, OBJECT_PATH, INTERFACE, method, params, None,
                         Gio.DBusCallFlags.NONE, 2000, None,
                         lambda c, res: box.append(c.call_finish(res)))
        self.assertTrue(pump(lambda: box), method)
        return box[0]

    def test_a_persons_recorder_leaves_for_the_machines(self):
        """The machine recorder appears (on the system bus): a person's
        recorder writes out and leaves; the machine's never watches."""
        import tempfile
        from pathlib import Path
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        watching, stopped, left = [], [], []

        def watch(appeared):
            watching.append(appeared)
            return lambda: stopped.append(True)
        ctx = collector_context(self, RENOIR)
        shared = Path(tmp.name) / "machine.sqlite3"
        shared.write_bytes(b"")                       # in the proccoli group: readable
        collector = metrics.Collector(ctx, Path(tmp.name) / "h.sqlite3", bus=False,
                                      on_superseded=left.append, watch_machine=watch,
                                      machine_history=shared)
        collector.start()
        self.assertEqual(len(watching), 1)
        with self.assertLogs("proccoli.metrics", "INFO") as logs:
            watching[0](4321)
        self.assertEqual(left, [4321])
        self.assertIn("the machine recorder (PID 4321) serves the readings", logs.output[0])
        collector.stop()
        self.assertEqual(stopped, [True])
        machine = metrics.Collector(collector_context(self, RENOIR),
                                    Path(tmp.name) / "m.sqlite3", bus=False,
                                    machine=True, watch_machine=watch)
        machine.start()
        self.addCleanup(machine.stop)
        self.assertEqual(len(watching), 1)           # the machine's doesn't watch itself

    def test_someone_outside_the_group_keeps_their_own_recorder(self):
        """They can't read the machine recorder, so theirs keeps recording
        when it appears."""
        import tempfile
        from pathlib import Path
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        watching, left = [], []
        ctx = collector_context(self, RENOIR)
        shared = Path(tmp.name) / "machine.sqlite3"
        shared.write_bytes(b"")
        ctx.system.unreadable.add(str(shared))         # not in the proccoli group
        collector = metrics.Collector(ctx, Path(tmp.name) / "h.sqlite3", bus=False,
                                      on_superseded=left.append,
                                      watch_machine=lambda a: watching.append(a) or (lambda: None),
                                      machine_history=shared)
        collector.start()
        self.addCleanup(collector.stop)
        with self.assertLogs("proccoli.metrics", "INFO") as logs:
            watching[0](4321)
        self.assertEqual(left, [])
        self.assertIn("keeps recording", logs.output[-1])

    def test_without_a_bus_it_stays(self):
        lost = []
        service = MetricsService(self.ctx.devices, self.ctx.ticker, on_superseded=lost.append)
        conn = self.connect()
        conn.close_sync(None)
        with self.assertLogs("proccoli.metrics_service", "WARNING"):
            service._name_lost(conn)
        self.assertEqual(lost, [])


if __name__ == "__main__":
    unittest.main()

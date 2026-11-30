"""The recorder's documented messages: built from real devices, checked
against the published schema, read back by the readers, and served on
the bus beside the old form."""

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)

from gi.repository import Gio, GLib  # noqa: E402

from helpers import LAPTOP, RENOIR, PrivateBus, pump_until  # noqa: E402
from proccoli.devices.base import Snapshot  # noqa: E402
from proccoli.metrics_bus import BUS_NAME, INTERFACE, OBJECT_PATH  # noqa: E402
from proccoli.metrics_service import MetricsService, device_info  # noqa: E402
from proccoli.protocol import VERSION, messages, reader  # noqa: E402
from test_metrics_service import collector_context  # noqa: E402

SCHEMA = os.path.join(HERE, "..", "data", "protocol", "proccoli-protocol-1.schema.json")

try:
    import jsonschema
except ImportError:                      # python3-jsonschema isn't installed
    jsonschema = None


def validator():
    with open(SCHEMA, encoding="utf-8") as f:
        schema = json.load(f)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def built(test, root):
    """Every message the recorder builds for a fixture machine, as sent."""
    ctx = collector_context(test, root)
    ctx.devices.start()
    ctx.devices.refresh(1.0)
    ctx.devices.refresh(2.0)
    monitors = ctx.devices.monitors()
    described = [device_info(m) for m in monitors]
    found = {m.info.id: m.message_reading() for m in monitors if m.latest is not None}
    service = MetricsService(ctx.devices, ctx.ticker, settings=ctx.settings)
    out = [messages.devices(described), messages.readings(1_700_000_000_000, found),
           messages.device_added(described[0]), messages.device_removed(described[0]["id"]),
           service.status()]
    return [json.loads(messages.dumps(m)) for m in out]


class SchemaTest(unittest.TestCase):
    @unittest.skipIf(jsonschema is None, "python3-jsonschema isn't installed")
    def test_every_message_from_two_machines_matches_the_schema(self):
        check = validator()
        kinds = set()
        for root in (LAPTOP, RENOIR):
            for message in built(self, root):
                errors = [e.message for e in check.iter_errors(message)]
                self.assertEqual(errors, [], (root, message["type"]))
                if message["type"] == "devices":
                    kinds |= {d["kind"] for d in message["devices"]}
        self.assertTrue({"cpu", "memory", "gpu", "drive", "network"} <= kinds, kinds)

    @unittest.skipIf(jsonschema is None, "python3-jsonschema isn't installed")
    def test_the_schema_refuses_another_major_version(self):
        check = validator()
        self.assertFalse(check.is_valid({"protocol": [2, 0], "type": "status"}))
        self.assertTrue(check.is_valid(messages.device_removed("cpu")))

    def test_readings_carry_every_value_with_its_unit(self):
        readings = built(self, LAPTOP)[1]
        cpu = readings["devices"]["cpu"]
        self.assertEqual(readings["protocol"], list(VERSION))
        self.assertIn("usage", cpu["values"])
        self.assertEqual(cpu["units"]["usage"], "%")
        self.assertLessEqual(set(cpu["units"]), set(cpu["values"]) | set(cpu["state"]))
        self.assertEqual(cpu["units"]["frequency"], "Hz")
        gpu = [d for i, d in readings["devices"].items() if i.startswith("gpu")]
        self.assertTrue(gpu and all("processes" in d for d in gpu))


class RebuildTest(unittest.TestCase):
    def test_the_window_rebuilds_every_snapshot_from_its_message(self):
        from proccoli.devices import from_protocol
        for root in (LAPTOP, RENOIR):
            ctx = collector_context(self, root)
            ctx.devices.start()
            ctx.devices.refresh(1.0)
            ctx.devices.refresh(2.0)
            for m in ctx.devices.monitors():
                if m.latest is None:
                    continue
                sent = json.loads(messages.dumps(m.message_reading()))
                rebuilt = from_protocol.snapshot(m.info.kind.value, sent, m.latest.time)
                self.assertEqual(rebuilt, m.latest, (root, m.info.id))

    def test_what_a_message_lacks_keeps_its_default(self):
        from proccoli.devices import from_protocol
        snap = from_protocol.snapshot("network", {"usage": None, "values": {"rx": "x"},
                                                  "state": {"network-name": 4}}, 3.0)
        self.assertEqual((snap.rx_bps, snap.network_name, snap.time), (0.0, None, 3.0))
        self.assertEqual(type(from_protocol.snapshot("npu", {"usage": 5}, 1.0)), Snapshot)
        self.assertIsNone(from_protocol.snapshot("cpu", None, 1.0))


class MessagesTest(unittest.TestCase):
    def test_numbers_json_cant_carry_are_none(self):
        snap = Snapshot(1.0, usage=float("nan"), usage_text="", detail_text="")
        self.assertIsNone(messages.reading(snap)["usage"])
        self.assertEqual([messages.number(v) for v in (True, "3", float("inf"), 4)],
                         [None, None, None, 4])

    def test_a_failed_device_says_why(self):
        device = messages.device({"id": "x", "name": "X", "failed": {"message": "no", "details": "t"}})
        self.assertEqual(device["failed"], {"message": "no"})
        self.assertEqual(device["kind"], "")


class ReaderTest(unittest.TestCase):
    def test_a_reader_takes_its_own_major_version_only(self):
        self.assertTrue(reader.accepts({"protocol": [1, 7], "type": "readings", "new": 1}))
        for other in ({"protocol": [2, 0], "type": "readings"}, {"type": "readings"},
                      {"protocol": [1, 0]}, [], None):
            self.assertFalse(reader.accepts(other), other)

    def test_a_reading_ignores_what_it_cant_read(self):
        self.assertEqual(reader.Reading.from_message({"usage": 4, "usage_text": "4 %", "x": 1}),
                         reader.Reading(4.0, "4 %", ""))
        self.assertEqual(reader.Reading.from_message({"usage": "x"}).usage, None)
        self.assertEqual(reader.Reading.from_message(None), reader.Reading())
        self.assertEqual(reader.readings({"devices": "x"}), {})

    def test_the_old_form_becomes_the_same_messages(self):
        from proccoli.devices import snapshot_codec
        from proccoli.gpu.backend import GpuProcessUsage
        snap = Snapshot(1.0, usage=42.0, usage_text="42 %", detail_text="3 of 8 GB")
        old = {"cpu": {"snapshot": snapshot_codec.encode(snap)},
               "gpu": {"snapshot": None, "gpu": {"processes": snapshot_codec.encode(
                   {7: GpuProcessUsage(7, usage=60.0)})}}}
        message = reader.from_old_readings(5, old)
        self.assertTrue(reader.accepts(message))
        self.assertEqual(reader.readings(message)["cpu"], reader.Reading(42.0, "42 %", "3 of 8 GB"))
        self.assertEqual(reader.gpu_use(message), {7: 60.0})
        if jsonschema is not None:
            self.assertEqual([e.message for e in validator().iter_errors(message)], [])


class BusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bus = PrivateBus()

    @classmethod
    def tearDownClass(cls):
        cls.bus.stop()

    def call(self, conn, method, reply="(s)"):
        """Call the recorder, answering it meanwhile: it runs on this
        thread's main loop."""
        out = []
        conn.call(BUS_NAME, OBJECT_PATH, INTERFACE, method, None,
                  GLib.VariantType.new(reply) if reply else None, Gio.DBusCallFlags.NONE,
                  5000, None, lambda c, r: out.append(c.call_finish(r)))
        self.assertTrue(pump_until(lambda: out))
        return out[0].unpack()[0] if reply else None

    def test_describe_listen_and_message_beside_the_old_form(self):
        ctx = collector_context(self, LAPTOP)
        ctx.start()
        service = MetricsService(ctx.devices, ctx.ticker, settings=ctx.settings)
        service.start(self.bus.connect(self))
        self.addCleanup(service.stop)
        conn = self.bus.connect(self)
        got = {"Message": [], "Readings": []}
        for name in got:
            conn.signal_subscribe(None, INTERFACE, name, OBJECT_PATH, None,
                                  Gio.DBusSignalFlags.NONE,
                                  lambda *a: got[a[4]].append(a[5].unpack()[-1]))
        devices = json.loads(self.call(conn, "Describe"))
        self.assertEqual((devices["type"], devices["protocol"]), ("devices", list(VERSION)))
        self.assertIn("cpu", [d["id"] for d in devices["devices"]])
        status = json.loads(self.call(conn, "Status"))
        self.assertEqual(status["type"], "status")

        self.call(conn, "Listen", reply=None)
        self.assertTrue(pump_until(lambda: service.subscribers))
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: got["Message"]))
        message = json.loads(got["Message"][0])
        self.assertEqual(message["type"], "readings")
        self.assertTrue(message["devices"])              # what has a first reading
        self.assertTrue(all("values" in d for d in message["devices"].values()))
        self.assertEqual(got["Readings"], [])            # only the form asked for

        self.call(conn, "Subscribe", reply=None)
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: got["Readings"]))
        self.call(conn, "Unsubscribe", reply=None)
        self.assertTrue(pump_until(lambda: not service.forms))


if __name__ == "__main__":
    unittest.main()

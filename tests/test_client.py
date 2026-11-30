"""The shared client of the running recorder: the window, --watch and the
browser view all read it through ``RecorderClient``. On a private bus
with a real recorder (and one older than the protocol), and on a fake
transport for what a real recorder won't send."""

import json
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)

from helpers import RENOIR, PrivateBus, pump_until  # noqa: E402
from proccoli.client import recorder  # noqa: E402
from proccoli.client.recorder import RecorderClient  # noqa: E402
from proccoli.client.transports import (  # noqa: E402
    UNKNOWN_METHOD, CallFailed, DBusTransport, Transport)
from proccoli.devices.remote_monitors import described_of  # noqa: E402
from proccoli.metrics_service import MetricsService  # noqa: E402
from proccoli.protocol import messages  # noqa: E402
from test_metrics_service import collector_context  # noqa: E402
from test_remote import OldRecorder  # noqa: E402


class Seen:
    """What a client handed on, in order."""

    def __init__(self):
        self.devices = []
        self.messages = []
        self.statuses = []
        self.old = []

    def client(self, transport, old=False):
        return RecorderClient(
            transport, on_devices=self.devices.append,
            on_message=lambda m, t: self.messages.append((m, t)),
            on_status=lambda c, r, d: self.statuses.append((c, r)),
            on_old_readings=(lambda t, p: self.old.append(p)) if old else None)

    def reasons(self):
        return [r for _c, r in self.statuses]


@unittest.skipUnless(shutil.which("dbus-daemon"), "no dbus-daemon")
class BusTest(unittest.TestCase):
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

    def test_follows_the_recorder_starting_sending_and_stopping(self):
        seen = Seen()
        client = seen.client(DBusTransport(self.bus.connect(self)))
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: seen.reasons() == [recorder.GONE]))
        self.assertFalse(client.connected)

        ctx, service = self.serve()
        self.assertTrue(pump_until(lambda: client.connected))
        self.assertEqual(seen.reasons()[-1], recorder.RECEIVING)
        ids = [d["id"] for d in seen.devices[-1]]
        self.assertIn("cpu", ids)
        self.assertTrue(all(messages.INTERNAL in d for d in seen.devices[-1]))
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: seen.messages))
        message, text = seen.messages[0]
        self.assertEqual((message["type"], json.loads(text)), ("readings", message))

        client.stop()                                     # tells the recorder
        self.assertTrue(pump_until(lambda: not service.subscribers))
        self.assertFalse(client.connected)

    def test_a_recorder_that_stops_is_reported_and_found_again(self):
        _ctx, service = self.serve()
        seen = Seen()
        client = seen.client(DBusTransport(self.bus.connect(self)))
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: client.connected))
        service.stop()
        self.assertTrue(pump_until(lambda: seen.reasons()[-1] == recorder.GONE))
        self.serve()
        self.assertTrue(pump_until(lambda: client.connected))
        self.assertEqual(len(seen.devices), 2)

    def test_an_old_recorder_is_read_in_its_old_form(self):
        ctx, _service = self.serve(OldRecorder)
        seen = Seen()
        client = seen.client(DBusTransport(self.bus.connect(self)))
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: client.connected))
        self.assertTrue(client.old_form)
        cpu = next(d for d in seen.devices[0] if d["id"] == "cpu")
        self.assertEqual(described_of(cpu)["kind"], "cpu")
        self.assertIn("icon", described_of(cpu))     # the rest of what it said, kept
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: seen.messages))
        self.assertEqual(seen.messages[0][0]["type"], "readings")

    def test_a_reader_can_take_the_old_readings_as_they_were_sent(self):
        ctx, _service = self.serve(OldRecorder)
        seen = Seen()
        client = seen.client(DBusTransport(self.bus.connect(self)), old=True)
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: client.connected))
        ctx.ticker.tick_now()
        self.assertTrue(pump_until(lambda: seen.old and seen.old[-1]))
        self.assertTrue(all("snapshot" in d for d in seen.old[-1].values()))
        self.assertEqual(seen.messages, [])

    def test_the_recorders_own_methods_are_called_only_while_connected(self):
        _ctx, _service = self.serve()
        answers = []
        client = Seen().client(DBusTransport(self.bus.connect(self)))
        self.assertFalse(client.call("Flush", done=lambda a, f: answers.append(f)))
        client.start()
        self.addCleanup(client.stop)
        self.assertTrue(pump_until(lambda: client.connected))
        self.assertTrue(client.call("Flush", done=lambda a, f: answers.append(f)))
        self.assertTrue(pump_until(lambda: answers))
        self.assertIsNone(answers[0])
        self.assertTrue(client.call("NoSuchMethod", done=lambda a, f: answers.append(f)))
        self.assertTrue(pump_until(lambda: len(answers) == 2))
        self.assertEqual(answers[1].name, UNKNOWN_METHOD)


class FakeTransport(Transport):
    """A recorder that answers each method as told, at once."""

    def __init__(self, answers=None, open_error=None):
        self.answers = answers or {}
        self.open_error = open_error
        self.calls = []
        self.handlers = {}
        self.appeared = self.vanished = None

    def open(self, ready):
        ready(self.open_error)

    def watch(self, appeared, vanished):
        self.appeared, self.vanished = appeared, vanished

    def unwatch(self):
        self.appeared = self.vanished = None

    def listen(self, signal, handler):
        self.handlers[signal] = handler

    def unlisten(self):
        self.handlers.clear()

    def call(self, method, args=None, done=None, reply=None):
        self.calls.append(method)
        if done is not None:
            done(*self.answers.get(method, (None, None)))

    @property
    def usable(self):
        return True

    def send(self, signal, *args):
        self.handlers[signal](*args)


DESCRIBED = messages.dumps(messages.devices([{"id": "cpu", "kind": "cpu", "name": "CPU"}]))


class FakeTransportTest(unittest.TestCase):
    def test_no_way_to_the_recorder_says_why(self):
        seen = Seen()
        seen.client(FakeTransport(open_error="no bus here")).start()
        self.assertEqual(seen.statuses, [(False, recorder.NO_BUS)])

    def test_another_major_version_is_refused(self):
        seen = Seen()
        transport = FakeTransport({"Describe": ('{"protocol": [2, 0], "type": "devices"}', None)})
        seen.client(transport).start()
        with self.assertLogs("proccoli.client.recorder", "WARNING"):
            transport.appeared()
        self.assertEqual(seen.reasons(), [recorder.UNREADABLE])
        self.assertNotIn("Listen", transport.calls)

    def test_a_recorder_that_doesnt_answer_isnt_connected(self):
        seen = Seen()
        transport = FakeTransport({"Describe": (None, CallFailed("", "timed out"))})
        seen.client(transport).start()
        transport.appeared()
        self.assertEqual(seen.statuses, [(False, recorder.NO_ANSWER)])

    def test_only_complete_messages_of_the_form_being_read_are_handed_on(self):
        seen = Seen()
        transport = FakeTransport({"Describe": (DESCRIBED, None)})
        client = seen.client(transport)
        client.start()
        transport.appeared()
        self.assertEqual(seen.reasons(), [recorder.RECEIVING])
        for text in ('{"protocol": [1, 1], "type": "device-added", "device": {}}',
                     '{"protocol": [1, 1], "type": "device-removed"}', "not json"):
            transport.send("Message", text)
        transport.send("Readings", 1, 2, '{"cpu": {}}')        # the other form
        transport.send("DeviceRemoved", "cpu")
        self.assertEqual(seen.messages, [])
        transport.send("Message", messages.dumps(messages.device_removed("cpu")))
        self.assertEqual(seen.messages[0][0]["id"], "cpu")

    def test_an_old_recorders_devices_coming_and_going_become_messages(self):
        seen = Seen()
        transport = FakeTransport({"Describe": (None, CallFailed(UNKNOWN_METHOD, "")),
                                   "Devices": ("[]", None)})
        client = seen.client(transport)
        client.start()
        transport.appeared()
        self.assertEqual(transport.calls, ["Describe", "Devices", "Subscribe"])
        transport.send("DeviceAdded", json.dumps({"id": "net", "kind": "network", "icon": "x"}))
        transport.send("DeviceRemoved", "net")
        transport.send("Message", messages.dumps(messages.device_removed("cpu")))  # not read
        added, removed = (m for m, _t in seen.messages)
        self.assertEqual(described_of(added["device"])["icon"], "x")
        self.assertEqual((removed["type"], removed["id"]), ("device-removed", "net"))

    def test_stopping_unsubscribes_only_when_connected(self):
        transport = FakeTransport({"Describe": (DESCRIBED, None)})
        client = Seen().client(transport)
        client.start()
        client.stop()
        self.assertNotIn("Unsubscribe", transport.calls)
        client.start()
        transport.appeared()
        client.stop()
        self.assertEqual(transport.calls[-1], "Unsubscribe")
        self.assertIsNone(transport.appeared)


if __name__ == "__main__":
    unittest.main()

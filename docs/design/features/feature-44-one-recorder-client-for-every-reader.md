# Feature 44: One recorder client for every reader

Plan: [plan/features/feature-44-one-recorder-client-for-every-reader.md](../../plan/features/feature-44-one-recorder-client-for-every-reader.md)

*✅ Built (2026-12-04); in Unreleased.*

**Where it stands:** Built (2026-12-04). The client and the D-Bus transport carry every reader, and one rule picks the recorder they follow ([below](#which-recorder-each-reader-follows-f445)); the SSH transport is Feature 17's (F17.3).

**Project overview window:** nothing: this is a refactor with no new work-log data.

The window and `--watch` each have their own D-Bus client of the recorder, and the Web GUI and the machine-wide recorder would add more. This makes one client, with the transport chosen when it's built.

```mermaid
flowchart LR
    R["recorder"] --> SB["session bus"]
    R --> YB["system bus (Feature 25)"]
    R --> JL["JSON lines over SSH (Feature 17)"]
    SB & YB & JL --> C["RecorderClient"]
    C --> W["window: RemoteDeviceManager"]
    C --> T["--watch"]
    C --> WEB["--web server"]
```

## Decision: one client with swappable transports

**Status:** accepted (2026-11-30).

**Context:** Two copies of the same D-Bus client exist; three more ways of reading the recorder are planned.

**Decision:** Extract `RecorderClient` with a `Transport` interface, and rebuild the window's and `--watch`'s clients on it.

| Option | For | Against |
|---|---|---|
| **One client, transports behind an interface** | One place for start, stop and resubscribe; new transports in one file | The window's extra calls (`Retry`, `Detail`) need a place |
| A copy per front end | Each is simple | Every fix made three or four times; the system bus and SSH added to each |

**Consequences:** `watch/client.py` and `devices/remote.py` shrink to what they add on top. The client moves into the `proccoli` package (no Gtk), so the web server and the hub can use it.

## The shape (chosen 2026-11-30)

Since Feature 43 the window (`devices/remote.py`, `RemoteDeviceManager`)
and `--watch` (`watch/client.py`, `WatchClient`, which the browser view
uses too) speak the same protocol, and each holds its own copy of the
same work: watching the bus name, `Describe` then `Listen`, the
`Message` signal, the fallback to `Devices`/`Subscribe` on
`UnknownMethod`, a recorder that goes and comes back, and `Unsubscribe`
on the way out.

**Proposal:**

- `src/proccoli/client/recorder.py`: `RecorderClient(transport, on_devices,
  on_message, on_status)`, GLib only. It hands on protocol messages only
  (with each message's text, for the browser view); an older recorder's
  old form is turned into messages here, once. `connected`, `status` and
  `old_form` as today.
- `src/proccoli/client/transports.py`: `Transport` (`watch`, `call`,
  `listen`, `close`) and `DBusTransport(connection, auto_start)` for the
  session bus and the system bus. `JsonLines` (SSH) comes with
  Feature 17, which reads it.
- The window's own calls (`Retry`, `Flush`, `AttachDetail` with its file
  descriptor) go through `client.call`, D-Bus only; they aren't
  messages.
- **One snag until the old form is retired (F43.5):** with an older
  recorder the window needs the old class-tagged readings (the
  converted messages carry no `values`), so the client passes them on
  through one more callback, `on_old_readings`, which goes with F43.5.
- `WatchClient` and `RemoteDeviceManager` keep their names and
  interfaces, built on the client; their tests stay as they are.

**Chosen by the user (2026-11-30):** D-Bus transports now, the SSH one
with Feature 17; built now, with `on_old_readings` until the old form is
retired. (It was, with Feature 43 on 2026-12-04: the client has no
fallback and no `on_old_readings` now.)

## How it's built (2026-11-30)

```mermaid
sequenceDiagram
    participant R as reader (window or --watch)
    participant C as RecorderClient
    participant T as DBusTransport
    participant MS as MetricsService
    R->>C: start()
    C->>T: open (gets the bus), listen (Message), watch the name
    T-->>C: appeared
    C->>MS: Describe() (UnknownMethod: an older recorder, on_status(False, UNREADABLE))
    C-->>R: on_devices(protocol devices)
    C->>MS: Listen()
    C-->>R: on_status(True, RECEIVING)
    MS-->>C: Message (readings, device-added, device-removed)
    C-->>R: on_message(message, text)
    T-->>C: vanished
    C-->>R: on_status(False, GONE)
    R->>C: stop(): Unsubscribe() when connected
```

- `client/transports.py`: `Transport` (`open`, `watch`, `unwatch`,
  `listen`, `unlisten`, `call`, `usable`) and `DBusTransport`. A call's
  `done(answer, failed)` gets a `CallFailed(name, message)`, never a
  `GLib.Error`, so another transport can say the same. Every call has
  `NO_AUTO_START`; only the name watcher starts the recorder, with
  `auto_start`. `call_with_fd` (the window's `AttachDetail`) is D-Bus
  only.
- `client/recorder.py`: `RecorderClient`. `on_status(connected, reason,
  detail)` with one of `RECEIVING`, `GONE`, `NO_ANSWER`, `UNREADABLE`,
  `NO_BUS`; each reader words it its own way (the window's banner,
  `--watch`'s *not running*). Messages missing what their type needs are
  dropped here; a message of another major version is logged once per
  version. `call()` runs the recorder's own methods (`Retry`, `Flush`)
  only while connected.
- An old recorder's devices became protocol devices here until the
  old form was retired (Feature 43, 2026-12-04); a recorder that old is
  now `UNREADABLE`.
- `watch/client.py`: `WatchClient` keeps its callbacks and `running`,
  `gpu_use` (and, until Feature 43 retired the old form, `old_form`); it now also sends `Unsubscribe` when it
  stops, as the window always did.
- `devices/remote.py`: `RemoteDeviceManager` keeps its interface
  (`connected`, `status`, `auto_start`, `retry`, `flush`,
  `reconnect`, `start_elevated_detail`) and went from 369 lines to
  about 240.
- Tests: `tests/test_client.py` (on a private bus with a real recorder
  and an old one, and on a fake transport); the window's and
  `--watch`'s tests unchanged, apart from the one that reached into the
  manager for `Describe`.

## Which recorder each reader follows (F44.5)

**Today (2026-12-04) there are three rules,** written in three places:

| Reader | How it chooses | With the machine recorder running |
|---|---|---|
| The window (`app.py`, `machine_config.choose_recorder`) | The machine recorder when it serves on the system bus *and* this person may read its history (the `proccoli` group); otherwise their own, started by the bus | A member follows the machine's; anyone else gets their own |
| `--watch` (`metrics_bus.recorder_connection`) | Their own when it's running on the session bus; otherwise the system bus if the name has an owner there; otherwise the session bus, waiting | Anyone not in the group reaches the machine recorder, is refused, and sees *no answer* |
| The browser view (`web/run.py`) | Readings as `--watch`; history from their own file first, then the machine's | Readings and history can come from different recorders |

So the same person on the same machine can see a different recorder in
each front end, and `--watch` fails where the window works.

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | One rule for every reader, the window's: `choose_recorder` decides once (the machine's when it serves and you may read it, else your own), and `recorder_connection` and the browser view's history both follow that choice, through `System` | One answer everywhere; `--watch` no longer reaches a recorder it's refused by; the browser view's readings and history always match; tested once, display-free | `--watch` follows the machine recorder for a group member even when they also run their own (rare: the window doesn't start one then) |
| 2 | One rule, `--watch`'s: their own recorder first whenever it runs | Never surprises someone running their own | The window changes behavior; a member who starts their own by accident stops seeing the machine's history |
| 3 | Leave the rules, add the missing tests | No behavior change | Three rules to keep in step; the `--watch` failure stays |

Either way, choosing stays out of the transports: they're given a
connection or a bus, and `RecorderClient` doesn't know which recorder
it follows.

**Chosen by the user (2026-12-04):** option 1, the window's rule for
every reader.

**Built (2026-12-04):** `metrics_bus.find_recorder(system, own, machine)`
wraps `machine_config.choose_recorder` with `System.bus_name_owned` and
`System.readable`; `default_recorder(system, env)` gives it the two
history files. The window's `Application._recorder`, `--watch`
(`recorder_connection()`) and the browser view (`run_web`: one choice
for both `connect_recorder` and `history_opener`) all use it, once, at
start. Tested in `tests/test_machine_config.py` (`FindRecorderTest`).

**Found while building:** a person's own recorder stands down whenever
the machine recorder runs, even for someone outside the `proccoli`
group, who then has no recorder at all; the user guide says they keep
their own ([Bug 51](../bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md)).


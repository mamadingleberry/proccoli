# Feature 44: One recorder client for every reader

Plan: [plan/features/feature-44-one-recorder-client-for-every-reader.md](../../plan/features/feature-44-one-recorder-client-for-every-reader.md)

*🚧 In progress.*

**Where it stands:** The client and the D-Bus transport are built (2026-11-30), and the window and `--watch` read through them; the SSH transport waits for Feature 17, the automatic choice of bus for Feature 25.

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
- An old recorder's devices become protocol devices with
  `messages.device` (the rest in `x-proccoli`), which the window turns
  back with `described_of`, so it reads one form of device either way.
- `watch/client.py`: `WatchClient` keeps its callbacks and `running`,
  `gpu_use` and `old_form`; it now also sends `Unsubscribe` when it
  stops, as the window always did.
- `devices/remote.py`: `RemoteDeviceManager` keeps its interface
  (`connected`, `status`, `old_form`, `auto_start`, `retry`, `flush`,
  `reconnect`, `start_elevated_detail`) and went from 369 lines to
  about 240.
- Tests: `tests/test_client.py` (on a private bus with a real recorder
  and an old one, and on a fake transport); the window's and
  `--watch`'s tests unchanged, apart from the one that reached into the
  manager for `Describe`.

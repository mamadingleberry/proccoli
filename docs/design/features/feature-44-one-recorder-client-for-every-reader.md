# Feature 44: One recorder client for every reader

Plan: [plan/features/feature-44-one-recorder-client-for-every-reader.md](../../plan/features/feature-44-one-recorder-client-for-every-reader.md)

*Open: a proposed refactor, not built.*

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

**Status:** proposed (2026-11-29).

**Context:** Two copies of the same D-Bus client exist; three more ways of reading the recorder are planned.

**Decision:** Extract `RecorderClient` with a `Transport` interface, and rebuild the window's and `--watch`'s clients on it.

| Option | For | Against |
|---|---|---|
| **One client, transports behind an interface** | One place for start, stop and resubscribe; new transports in one file | The window's extra calls (`Retry`, `Detail`) need a place |
| A copy per front end | Each is simple | Every fix made three or four times; the system bus and SSH added to each |

**Consequences:** `watch/client.py` and `devices/remote.py` shrink to what they add on top. The client moves into the `proccoli` package (no Gtk), so the web server and the hub can use it.

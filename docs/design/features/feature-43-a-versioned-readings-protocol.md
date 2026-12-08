# Feature 43: A versioned readings protocol

Plan: [plan/features/feature-43-a-versioned-readings-protocol.md](../../plan/features/feature-43-a-versioned-readings-protocol.md)

*✅ Built (2026-12-04); in Unreleased.*

**Where it stands:** Built. The protocol is the only way to read the recorder: the window, `--watch` and the browser view all use it, and the old form was removed on 2026-12-04 ([PROTOCOL.md](../PROTOCOL.md#the-only-form)).

Today the recorder's readings on the wire are its Python classes turned into JSON. This makes the format a documented contract with a version, so the window, `--watch`, the Web GUI and other machines can read it without Proccoli's classes.

```mermaid
flowchart LR
    subgraph Today
      S1["Snapshot classes"] -->|"__type__ JSON"| W1["window: decode to classes"]
      S1 -->|"__type__ JSON"| T1["--watch: picks fields by hand"]
    end
    subgraph Proposed
      S2["Snapshot classes<br/>(recorder only)"] --> P["protocol/: documented messages, v1"]
      P -->|D-Bus| W2["window"]
      P -->|D-Bus| T2["--watch"]
      P -->|SSE| B["Web GUI"]
      P -->|"SSH, JSON lines"| H["Feature 17 hub"]
    end
```

**Project overview window:** nothing: this is a refactor with no new work-log data.

## Decision: a documented message format, separate from the classes

**Status:** proposed (2026-11-29).

**Context:** Three new readers are planned (the Web GUI, the hub over SSH, a machine recorder on the system bus), one of them in another language and one on another machine.

**Decision:** Write the format down (`PROTOCOL.md` and JSON Schemas), give it a version, and keep the snapshot classes inside the recorder.

| Option | For | Against |
|---|---|---|
| **A documented JSON format with a version** | Any language reads it; versions can differ between machines; testable against a schema | One mapping from each snapshot class to write and keep up |
| Keep the class-tagged JSON | No work | Every reader depends on Python class names; breaks across versions without warning |
| A binary format (protobuf, CBOR) | Smaller messages | A new dependency; JSON already fits D-Bus strings, SSE and SSH lines |

**Consequences:** Each snapshot class gets an `encode` to the documented form. Changing a field becomes a protocol change, with its version and a note in `PROTOCOL.md`.

## Built (2026-11-30)

[PROTOCOL.md](../PROTOCOL.md) is how it works now: the messages, the
version rule, the schema and the D-Bus calls. Where it differs from the
proposal below: each value's unit travels with the reading (`units`
beside `values`), not in the device list, so a value that appears later
carries its own; `status` keeps the recorder's existing fields and adds
`protocol` and `type`.

- **Beside the old calls, not instead of them:** `Describe`, `Listen`
  and the `Message` signal are new D-Bus members; the window's
  `Devices`, `Subscribe` and `Readings` are unchanged. The recorder
  records which form each subscriber asked for and encodes only those,
  so a lone `--watch` costs no snapshot encoding.
- **A reader falls back:** `WatchClient` calls `Describe`; on
  `UnknownMethod` (a recorder from before the protocol) it uses the old
  calls and converts their payloads into the same messages
  (`protocol.reader.from_old_*`).
- **The browser view forwards the readings message unread**; the page
  checks its major version.
- **Each monitor builds its own reading** (`Monitor.message_reading`;
  `GpuController` adds each process's share), so `protocol/` never
  imports a device class.

## Proposed design (2026-11-30)

Written when building started; the four open choices at the end are the
user's.

**What a device reports is already defined once:** each snapshot's
`stats_values()` and `stats_units()` name every reading the history and
the exports keep (`usage` %, `temperature` °C, `rx` B/s...). The
protocol reuses them, so the wire, the history and the exports name a
reading the same way, and a new reading reaches all three at once.

**Messages** (JSON objects, one per D-Bus signal, SSE event or SSH line;
every one carries `"protocol": [1, 0]`, major and minor):

| `type` | Fields |
|---|---|
| `devices` | `devices`: `[{id, kind, name, description, sort_name, units: {reading: unit}}]` |
| `readings` | `time` (ms since the epoch, UTC); `devices`: `{id: {usage, usage_text, detail_text, values: {reading: number or null}}}` |
| `device-added`, `device-removed` | one device as in `devices`; or its `id` |
| `status` | `version` (Proccoli's), `protocol`, `running_since` |

`usage` is a percent or `null`; `usage_text` and `detail_text` are the
short texts the sidebar shows, in the recorder's units. Each kind's
readings are listed in `PROTOCOL.md` from `stats_units()`.

**The version rule:** a reader accepts any message with its own major
version and ignores fields and readings it doesn't know; a new reading
or field is a minor bump, a renamed or removed one a major bump.

**Kept as they are:** the window's GPU *Details* samples (engines,
clients) and memory modules, until the open choice below.

**Chosen by the user (2026-11-30):**

1. *The GPU Details samples* stay an internal, unversioned extension
   that only the window reads: they change with each vendor's tool.
2. *The upgrade window:* the recorder sends both forms for one release,
   so a window newer than its recorder keeps working through an upgrade.
3. *How far this time:* the protocol, `PROTOCOL.md`, the schemas, and
   `--watch` and the browser view reading it (F43.1–F43.3); the window's
   pages move over later (F43.4–F43.5).
4. *Schema checks:* `python3-jsonschema`, test-only; the tests skip
   without it.

## The window on the protocol (built 2026-11-30)

**What's missing:** the protocol's `values` are what the history keeps,
but the window's pages also show figures it doesn't keep. Compared
field by field on the fixture machines:

| Kind | Shown but not in `values` |
|---|---|
| Processor | frequency, uptime |
| Memory | available |
| Drive | total read, total written |
| Network | total received, total sent, link speed, network name |
| Battery | state (charging, discharging, full) |
| Graphics card | whether encode and decode share one engine; the *Details* samples (internal, by choice) |

**Proposal:**

1. **Protocol 1.1** (a minor version: old readers ignore it): each
   reading gains `state`, `{name: number, string, boolean or null}`, the
   figures a page shows that the history doesn't keep, with their units
   in `units`. Built by each snapshot's `state_values()` beside
   `stats_values()`.
2. **The GPU Details samples travel inside the readings message** as one
   internal field, `x-proccoli-gpu`, which the schema allows and other
   readers ignore; it stays unversioned, as chosen. The window then
   needs only `Describe`, `Listen` and `Message`.
3. **The window rebuilds its snapshots from the messages**
   (`devices/from_protocol.py`, display-free: one function per kind), so
   the pages don't change and the snapshot classes no longer cross the
   bus. F43.5 then drops `Devices`, `Subscribe`, `Readings` and the
   class tags, one release after both forms shipped.

**Chosen by the user (2026-11-30):** all three as proposed. Built so:
`Snapshot.state_values()`/`state_units()` per kind; the devices message
also carries the rest of `Monitor.describe` in `x-proccoli` (the window
needs a device's icon, properties, chart lines, thread names, memory
modules and GPU identity, not only the GPU samples);
`RemoteDeviceManager` calls `Describe` and `Listen`, reads only the
form it asked for (`old_form`), and falls back to the old calls on
`UnknownMethod`. `tests/test_protocol.py` rebuilds every snapshot of
both fixture machines from its message and checks it equals the
original; `tests/test_remote.py` runs the window against a recorder
of each kind.

## Retiring the old form (F43.5)

Both forms shipped in v1.4.0 and v1.4.1, so the old one can go. What's
left of it:

- **The recorder** (`metrics_service`): `Devices`, `Subscribe`, the
  `Readings`, `DeviceAdded` and `DeviceRemoved` signals, and the
  per-subscriber forms (`OLD`, `wants`). `Unsubscribe` stays: protocol
  readers call it to stop.
- **The shared client** (`client/recorder.py`): the fallback on
  `UnknownMethod`, `old_form`, `on_old_readings`; with them
  `reader.from_old_devices`/`from_old_readings`, the window's
  `_on_old_readings` and `RemoteMonitor.feed`.
- **The tests:** `OldRecorder` and the old-form cases in `test_client`,
  `test_remote`, `test_watch` and `test_protocol`.

**What can't go as planned:** the plan's check, "no `__type__` outside
the recorder", conflicts with the choice to keep the GPU *Details*
samples internal. `x-proccoli-gpu` (the samples, processes, the GPU's
identity) and `x-proccoli` (memory modules) still carry
`snapshot_codec`'s class tags, and the window decodes them
(`remote_monitors`).

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | Remove the old form only; the class tags stay inside the two `x-proccoli` fields; the check becomes "no old calls or signals, and `snapshot_codec` used only for the `x-proccoli` fields" | Does what the release cycle promised; keeps the user's choice on the GPU samples | The class tags live on, internal |
| 2 | Also give the internal fields plain per-type encoders, no class tags | No `__type__` anywhere | Larger: one encoder per GPU sample type and vendor, for fields only the window reads |
| 3 | Wait another release | Older recorders keep working with new windows longer | The old code and tests stay; the promise was one release |

After any of them, a window from 1.3 or earlier can't read a newer
recorder (its banner says it isn't receiving readings), and a new window
with a 1.3 recorder says to update Proccoli: install both packages from
the same release.

**Chosen by the user (2026-11-30):** option 1, the old form only. The
class tags stay inside `x-proccoli` and `x-proccoli-gpu`; F43.5's check
is that no old calls or signals are left.

**Built (2026-12-04)** as chosen. `MetricsService` sends only `Message`, to `Listen` callers (all of them on the system bus, broadcast on the session bus), and nothing while nobody listens. `RecorderClient` treats `UnknownMethod` on `Describe` as `UNREADABLE`, logs that both packages should come from the same release, and calls nothing more; the window's banner then says to update Proccoli. Checked by `OneRecorderProtocolTest` (`tests/test_static.py`: no old name in any module outside `ui/`) and `test_the_old_calls_and_signals_are_gone` (`tests/test_protocol.py`: the introspection data offers only the documented calls and `Message`).

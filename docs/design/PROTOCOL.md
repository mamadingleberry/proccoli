# The readings protocol

[Design](../DESIGN.md) › The readings protocol

What the recorder promises any reader: its devices and readings as
plain, versioned JSON messages that need none of Proccoli's classes.
The window, `proccoli --watch` and the browser view read only these;
anything else (a script, another language, a hub reading several
machines) can too.
Built in [Feature 43](features/feature-43-a-versioned-readings-protocol.md).

The schema is
[`data/protocol/proccoli-protocol-1.schema.json`](../../data/protocol/proccoli-protocol-1.schema.json)
(JSON Schema 2020-12); `tests/test_protocol.py` checks every message
built from two fixture machines against it.

## Version rule

Every message has `"protocol": [major, minor]`, now `[1, 2]`
(`protocol.VERSION`), and a `type`. 1.1 added a reading's `state`;
1.2 let a `state` figure be a list of records (a Bluetooth adapter's
devices).

- A reader reads a message whose **major** version is its own, and
  ignores any other (`protocol.reader.accepts`; `--watch` logs it once,
  the browser view drops it).
- A reader **ignores fields and values it doesn't know**. So a **minor**
  version may add fields, message types, device kinds and values; the
  schema allows extra fields for that reason.
- Removing or renaming a field, changing its meaning or unit, or making
  an optional field required is a **major** version, and a release note.

## Messages

| `type` | Fields | Sent |
|---|---|---|
| `devices` | `devices`: list of *device* | `Describe()`'s answer |
| `readings` | `time`: integer ms since 1970 UTC; `devices`: `{id: reading}` | each update, as `Message` |
| `device-added` | `device`: *device* | as `Message`, when a drive or network appears |
| `device-removed` | `id` | as `Message`, when one goes |
| `status` | `version` (Proccoli's), `devices`, `subscribers`, `update_interval_ms`, `history`, `writing`, `session` | `Status()`'s answer |

A **device** is `{id, kind, name, description, sort_name}`, all strings,
plus `failed: {message}` when Proccoli couldn't read it. `kind` is
`cpu`, `memory`, `gpu`, `drive`, `network`, `battery` or `bluetooth`
(since 1.2) today (more may come in a minor version). `sort_name` orders devices of one kind.

A **reading** is:

| Field | Type | Meaning |
|---|---|---|
| `usage` | number or `null` | Percent, 0–100; `null` for a device without one (a network) |
| `usage_text` | string | The short text a tile shows ("42 %", "3.1 MB/s") |
| `detail_text` | string | The line under it ("3.2 of 16 GB") |
| `values` | `{name: number or null}` | Every value the history records for it, by the history's names (`usage`, `temperature`, `cpu0`, `rx`, …) |
| `state` | `{name: number, string, boolean, null or a list of records}` | Since 1.1: what a page shows that the history doesn't keep (below); since 1.2 a figure may be a list of records, each `{name: number, string, boolean or null}` |
| `units` | `{name: unit}` | Each value's and figure's unit (`%`, `°C`, `B/s` and so on) |
| `processes` | `{pid: percent}` | Graphics cards only: each process's share of the card |

`values` and `units` are the snapshot's `stats_values()` and
`stats_units()`, so the protocol, the history and the exports name every
value the same way. `null` is a value Proccoli couldn't read this time
(JSON can't carry NaN).

`state` is the snapshot's `state_values()` (units in `state_units()`):

| Kind | `state` |
|---|---|
| `cpu` | `frequency` (Hz), `uptime` (s) |
| `memory` | `available` (B) |
| `drive` | `total-read`, `total-written` (B) |
| `network` | `total-rx`, `total-tx` (B), `link-speed` (Mb/s), `network-name` |
| `battery` | `state` (`Charging`, `Discharging`, `Full`, …) |
| `bluetooth` | `powered`, `discoverable` (booleans); `devices`: the connected devices, each `{name, kind, icon, battery, codec, key}` (`battery` in %, or `null`; `codec` such as `AAC`, or empty; `key`: a short keyed hash naming the device's `battery-<key>` value, or empty). Never an address. Its `values` are `rx` and `tx` (B/s, `null` while the adapter is off) and each device's `battery-<key>` (%) |
| `gpu` | `combined-video`, `shared-memory`, `power-is-package` (booleans), `power-cap` (W) |

## Proccoli's own fields

Proccoli's window needs more than the protocol promises, and reads it
from two **unversioned** fields any other reader ignores (as it ignores
any field it doesn't know): a device's `x-proccoli` (the rest of what the
monitor says of itself: its icon, properties, chart lines, a processor's
thread names, the memory modules, a graphics card's identity and plan)
and a graphics card reading's `x-proccoli-gpu` (the *Details* state and
sample, and each process's encode, decode and memory use). They may
change in any release; nothing outside Proccoli should read them.

## Carried by

- **D-Bus** (the recorder's `…Metrics` interface,
  [DESIGN_API.md §3](DESIGN_API.md#3-d-bus-iogithubmamadingleberryproccolimetrics)):
  `Describe() → s` gives the `devices` message; `Listen()` subscribes the
  caller, after which each `readings`, `device-added` and
  `device-removed` message comes as the `Message(s)` signal; `Status()`
  gives the `status` message. `Unsubscribe()` stops it. On the system
  bus, `Message` goes only to callers that asked with `Listen`.
- **Server-Sent Events** (the browser view's `/api/live`): each
  `readings` message is a `readings` event, passed on unread.
- **SSH** (planned, [Feature 17](features/feature-17-the-web-gui-for-machines-on.md)):
  one message per line.

## The only form

The protocol is the only way to read the recorder. The form before it
(`Devices()`, `Subscribe()`, the `Readings`, `DeviceAdded` and
`DeviceRemoved` signals with class-tagged snapshots) was served beside
it from v1.4.0 to v1.7.1, so either half could be upgraded first, and
then removed (Feature 43). The window turns the messages back into its
snapshot classes (`devices/from_protocol.py`), so its pages are
unchanged; the class tags it needs travel in `x-proccoli` and
`x-proccoli-gpu`.

A reader that finds a recorder older than the protocol (`Describe`
answers `org.freedesktop.DBus.Error.UnknownMethod`) asks it nothing
more: it logs a warning and says to update Proccoli (the window's
banner; `--watch` and the browser view: no recorder). Both packages come
from the same release, so this happens only partway through an upgrade
from before v1.4.0. `tests/test_protocol.py`
`test_the_old_calls_and_signals_are_gone` checks the interface offers
nothing else.

**Not in the protocol:** the GPU *Details* samples (engines, clients,
the vendor tool's figures). They're in `x-proccoli-gpu`, above.

## Where it lives

`src/proccoli/protocol/`: `messages.py` builds the messages (the
recorder; `Monitor.message_reading`), `reader.py` reads them
(`accepts`, `Reading`, `readings`, `gpu_use`).
Neither imports a device class, so `--watch` stays small
(`tests/test_watch.py` checks that no device module loads).

`src/proccoli/client/`: `RecorderClient` (`recorder.py`), every reader's
link to the recorder, which finds it, follows it coming and going,
listens, and
hands its reader each one; `transports.py`, how it reaches the recorder
(`DBusTransport`: the session or the system bus). Built in
[Feature 44](features/feature-44-one-recorder-client-for-every-reader.md);
`tests/test_client.py`.

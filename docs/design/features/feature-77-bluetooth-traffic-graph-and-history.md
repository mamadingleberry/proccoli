# Feature 77: Bluetooth traffic graph and history

Plan: [plan/features/feature-77-bluetooth-traffic-graph-and-history.md](../../plan/features/feature-77-bluetooth-traffic-graph-and-history.md)

*✅ Built in v1.6.0.*

### Context

After Feature 76 the *Bluetooth* page shows state but no history.
[Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md) found that each adapter's counters (bytes and packets sent and
received, errors: what `hciconfig -a` prints) come from the
`HCIGETDEVINFO` ioctl on a raw HCI socket, which an ordinary user may
open: Python's `socket.AF_BLUETOOTH` and `fcntl.ioctl` read them. The
counters are per adapter; nothing counts per device. Device addresses
are personal data.

### Options

**1. Where each device's battery history goes**

| Option | How | For | Against |
|---|---|---|---|
| **1A (recommended): a column per device in its adapter's history** | The adapter's table (`d_bluetooth-hci0`) gets `rx`, `tx`, then a `battery-<key>` reading per device the first time it connects (`ensure_columns` already adds columns as readings appear); the reading's display name is the device's name | No schema change; one page, one table; a device that comes back writes to the same column; exports and the browser view read it like any other reading | A table that only grows wider, one column for each device ever connected (a few dozen at most) |
| 1B: a history device per Bluetooth device | Each device gets its own `device` row and `d_…` table | Each device's history stands on its own | Devices that aren't pages in the window; a table each; Feature 49's stable identity work, done here early |
| 1C: no battery history | Traffic only | Smallest | Loses the "how fast do my headphones run down" answer the spike found most wanted |

**2. The key that stays the same for a device (`battery-<key>`)**

| Option | How | For | Against |
|---|---|---|---|
| **2A (recommended): a keyed hash of the address** | HMAC-SHA-256 of the address with a random secret made once and kept in the history's `meta` table, cut to 12 hex characters | Stable across renames and reconnects; the address can't be got back from the history or an export, and the same headphones get different keys in different people's histories | A secret to keep; a history copied without its `meta` row starts new keys (it never is: `meta` is in the same file) |
| 2B: the device's name, as a slug | `battery-studio-headphones` | Readable; nothing to keep | Renaming the device starts a new line; two devices with the same name share one |
| 2C: a plain hash of the address | SHA-256, no secret | Stable, simple | Bluetooth addresses are few enough that a plain hash can be reversed by trying them all |

**3. What leaves the recorder**

| Option | How | For | Against |
|---|---|---|---|
| **3A (recommended): names, never addresses** | Exports and the browser view name each battery column by the device's name, as the page does; the key appears only as the column name | Matches the page and the export's other columns; exports are already readable only by you | A device's name ("Alex's headphones") is in your exports, like your computer's name already is |
| 3B: numbered devices | "Device 1", "Device 2" in exports | Nothing personal in an export | An export you can't read without the window open beside it |

**Traffic** is the same in every option: each adapter's bytes received and sent per second, from the `HCIGETDEVINFO` ioctl on a raw HCI socket (no rights needed), through `System.hci_dev_info(index)`, graphed and stored like a network connection's (`rx`, `tx` in B/s). There are no totals: the 32-bit counters wrap after 4 GB, so a total would mislead. An adapter that's off reports no rate (a gap, not zero). Checked here as an ordinary user: `struct hci_dev_info` is 92 bytes with the kernel's natural alignment (3 bytes of padding after `features`), the ten `hci_dev_stats` counters last; `byte_rx` and `byte_tx` are 32-bit and wrap, so a rate takes the difference modulo 2³².

### Decision

*Decided 2026-12-02 with the user (step F77.1):* 1A, 2A and 3A.

- Each adapter's history has `rx` and `tx` (B/s), and a `battery-<key>` reading for each device that has connected with a battery, named in the history by the device's name.
- `<key>` is the first 12 hex characters of HMAC-SHA-256 over the device's address, with a random secret made once and kept in the history's `meta` table. The address itself is never written.
- Exports and the browser view show a battery column by the device's name, never by its address.

### Trade-offs

- An adapter's table grows a column for each device that ever connected with a battery: a few dozen at most, and an empty column costs nothing.
- The device's name in the history is the one it had when its column was made; a renamed device keeps its line under the old name.
- Per-device traffic isn't possible: the kernel counts per adapter.
- The secret is in the same file as the keys. Someone who has the history file (or an export that includes the database) and knows an address could check whether that device ever connected; they can't list the addresses. Exports' CSV and JSON files and the browser view never carry the secret. *Delete History* removes it, so devices get new keys.
- The window builds its own `DeviceKeys` with a secret for that run only: it graphs from the recorder's readings, which carry the recorder's keys, so its own are used only in demo mode and tests.

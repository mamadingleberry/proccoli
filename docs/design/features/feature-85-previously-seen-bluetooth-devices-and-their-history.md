# Feature 85: Previously seen Bluetooth devices and their history

Plan: [plan/features/feature-85-previously-seen-bluetooth-devices-and-their-history.md](../../plan/features/feature-85-previously-seen-bluetooth-devices-and-their-history.md)

*Not started.*

### Context

Since [Feature 80](feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md), each connected Bluetooth device has a sidebar entry and a page, and its entry goes when it disconnects (Feature 80's option 3A). Its battery is already in the history, as a `battery-<key>` column on the adapter's table ([Feature 77](feature-77-bluetooth-traffic-graph-and-history.md)); `<key>` is a keyed hash of the address, and the adapter's `device_info` maps each key to a name. What the history doesn't keep: which devices exist, their kind and icon, when they were connected, and anything but the battery. So once a device disconnects, Proccoli has no way to list it or open its page.

### Options

**1. Where devices that aren't connected appear**

| Option | How | For | Against |
|---|---|---|---|
| **A. On the Bluetooth page** (recommended) | A *Previously Connected* list under the connected devices, each with *Last Seen*; a row opens the device's page, with its graphs | The sidebar still shows what's connected now; nothing grows there | One click further away |
| B. In the sidebar, as *Not Connected* | Every known device keeps its entry, its meter empty (Feature 80's option 3B) | Always one click away | A sidebar that only grows; entries for a friend's phone that connected once |
| C. Both, with a setting | The page's list always; sidebar entries if turned on | Each person picks | One more preference |

**2. How the history stores a device**

| Option | How | For | Against |
|---|---|---|---|
| **A. Each device as a device of its own** (recommended) | The recorder reports `bluetooth-device-<key>` with its own `d_` tables (battery, connected, codec), plus a `bluetooth_device` table of names and times; the adapter keeps `rx` and `tx` | Minutes and hours roll up, retention and export work as for any device; `--watch` and the browser view see devices too | A schema and protocol change; the old `battery-` lines are copied over once |
| B. More columns on the adapter's table | `connected-<key>` beside `battery-<key>`, names in `device_info` | No migration | The adapter's table widens with every device ever seen; nothing else can read a device apart |

**3. How long a device is kept**

| Option | How | For | Against |
|---|---|---|---|
| **A. As long as its readings, plus *Forget Device*** (recommended) | A device stays listed while the history has any of its readings; *Forget Device* removes it and its readings now | Follows the history's own size cap; nothing new to set | A device seen once stays listed for weeks |
| B. A setting, *Forget Devices After* (default 90 days) | Devices not seen for that long go | Short lists | Another preference; may drop history the size cap would keep |

**Privacy:** the address is never written, as now; names are already kept for the battery lines. A forgotten device's name and readings go from the history file; exports made earlier keep them.

### Several devices at once, in the demo and the tests

The user asked (2026-12-03) that the demo and the tests cover several devices connected at once, and what that means for the database.

- **The demo:** the made-up computer already has four connected devices (headphones, a mouse, a keyboard, a phone with no battery). It gains devices that come and go while it runs (a game controller that connects and disconnects every few minutes) and two that were seen before and aren't connected (a speaker, a second pair of headphones), with a made-up history going back days, so *Previously Connected* and its graphs show in `--demo` and in the screenshots.
- **The tests**, each with several devices:
  - four connected at once, each writing to its own tables in the same commit;
  - one disconnecting while the others stay, then coming back: the same key, the same tables, a gap where it was away;
  - two adapters: a device keeps one identity whichever adapter it connects through (the key comes from its address, not the adapter);
  - a device renamed: the name changes, its history doesn't;
  - *Forget Device* on one of several: only its rows and tables go;
  - many devices seen over time (say 50): the listing, the size cap and housekeeping stay quick;
  - the migration from a version 2 file whose adapter has several `battery-<key>` lines.
- **The database:**
  - Three tables per device (`d_`, `_m`, `_h`) means devices seen once still cost tables; housekeeping drops the tables of a device with no readings left, and the `bluetooth_device` row with them.
  - A device's tables are created in the commit that first writes to them, so several devices connecting at once don't race (the recorder is the only writer).
  - First seen, last seen and connection times are written at connect and disconnect, and last seen moves forward at each commit while connected, so a crash loses at most one commit's worth.
  - Forgetting is one transaction (the row, the tables, the old adapter lines) and asks the recorder over D-Bus, since the window doesn't write the history.
  - The schema goes to version 3 with a tested migration; a version 3 file opened by an older recorder is refused, as now.

### Since Spike 25

[Spike 25](../spikes/spike-25-every-component-can-be-swapped-over-time.md) generalized this: every part is remembered. Feature 85 is built last, on [Feature 86](feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md) (the demo and tests), [87](feature-87-part-identity-for-each-kind.md) (identity), [88](feature-88-parts-and-roles-in-the-history.md) (parts in the history: the `bluetooth_device` table above becomes `part`) and [89](feature-89-past-parts-and-swaps-in-the-window.md) (the window's lists); what's left for it is the Bluetooth page's *Previously Connected* list and the controller that comes and goes in the demo.

### Decision

The user, 2026-12-03:
- Devices that aren't connected appear on the Bluetooth page, as *Previously Connected* (option 1A).
- Each device is a device of its own in the history (option 2A).
- A device is kept as long as its readings, with *Forget Device* (option 3A).
- The demo and the tests cover several devices at once, as above.

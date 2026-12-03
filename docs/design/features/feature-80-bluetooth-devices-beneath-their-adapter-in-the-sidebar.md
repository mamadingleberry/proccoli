# Feature 80: Bluetooth devices beneath their adapter in the sidebar

Plan: [plan/features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md](../../plan/features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md)

*✅ Built in v1.7.0.*

### Context

Since [Feature 76](feature-76-a-bluetooth-page-with-its-devices-and-batteries.md),
each Bluetooth adapter has one sidebar entry, and its connected devices
(headphones, a mouse, a phone) are rows on its page. Feature 76 weighed
one entry per device (its option 1B) and left it out because the sidebar
would change each time a device connects. The user has now asked for
it: each connected device as its own entry, beneath *Bluetooth*.

What's already there makes most of this cheap:

- The adapter's reading carries every connected device (`state.devices`:
  name, kind, icon, battery, codec and `key`, a keyed hash of the
  address, never the address itself).
- Each device's battery is already a line in the adapter's history
  (`battery-<key>`, [Feature 77](feature-77-bluetooth-traffic-graph-and-history.md)),
  so a device page can graph it, back as far as the history goes.
- The sidebar nests entries under a group entry (`sidebar_groups.py`,
  `Sidebar.group_of()`): expand and collapse, moving a group as a whole,
  and the group bars on a collapsed group.

### Options

**1. What the devices sit beneath**

| Option | How | For | Against |
|---|---|---|---|
| **A. The adapter's own entry** (recommended) | *Bluetooth* gets the expander a group has, and its devices sit beneath it; its page stays the adapter page (on or off, traffic, the device list) | Reads as people think of it: *Bluetooth*, then *Headphones*, *Mouse*; nothing new on a machine with one adapter | The sidebar's nesting, written for group pages, learns that an ordinary page can have entries beneath it |
| B. A *Bluetooth* group, like *Drives* | A group entry whose members are the adapter's entry and each device's | Uses the group machinery as it is, including the group's overview page | Two *Bluetooth* entries, one inside the other, on almost every machine; the group page repeats the adapter page |

**2. Where a device's page comes from**

| Option | How | For | Against |
|---|---|---|---|
| **A. The window, from the adapter's reading** (recommended) | The window adds a page for each device in the adapter's `state.devices` and removes it when the device goes; the page reads the adapter's monitor, filtered to its own `key` | No change to the recorder, the readings protocol or the history; a device appears on the next tick | A device page is a view of the adapter's monitor, not a monitor of its own: the Web UI and `--watch` would have to do the same to show devices apart |
| B. The recorder, as devices of their own | `BluetoothDiscoverer` reports each connected device as a `DeviceInfo` (`bluetooth-device-<key>`) with its own monitor and history | Every reader sees devices apart for free | A protocol and history change; a device appears only at the next rescan (5 s); battery history moves from the adapter's lines to the device's, and older history has to be carried over |

**3. When a device disconnects**

| Option | How | For | Against |
|---|---|---|---|
| **A. Its entry goes** (recommended) | The entry is there while the device is connected; its battery line stays on the adapter page's graph | The sidebar shows what's connected now, as the page's list does | Entries come and go (headphones back in their case); a page open on a device goes back to *Bluetooth* |
| B. Its entry stays, as *Not Connected* | Every device seen since Proccoli started keeps an entry, its meter empty | Nothing moves while you're watching | A list that only grows; a stale entry for a friend's phone that connected once |

**4. Turning it off**

| Option | How | For | Against |
|---|---|---|---|
| **A. With the other groups, in *Preferences › Sidebar*** (recommended) | *Bluetooth* joins the kinds in `sidebar-grouped-kinds` (on by default); off, the sidebar is as it was in 1.6.0: one entry per adapter | One place for every grouping choice; no new setting | — |
| B. Always on | No setting | Less to explain | People who liked one quiet entry can't have it back |

### What a device's entry and page show

- **Entry:** the device's name, its kind's icon (*Headphones*, *Mouse*,
  …), and its battery as the meter and the entry's chart, with its codec
  and *Playing* after it ("80 % · AAC · Playing"); with no battery,
  *Playing* or *Connected*, then its codec or kind, and no chart. The
  user asked for rx/tx per device where a chart makes no sense: Linux
  counts Bluetooth traffic only per adapter (`hci_dev_info`), and per
  connection only by capturing packets with administrator rights, so the
  entry shows what BlueZ does give per device: whether its audio link is
  playing (`MediaTransport1.State`), read as `BluetoothDevice.playing`.
- **Page:** a battery graph from the history (the device's own line,
  in its entry's color), and its state (*Playing*, *Connected*, *Not
  Connected*), kind, codec and adapter as properties.
  No traffic: the kernel counts traffic per adapter, not per device.
- **Order:** by name beneath the adapter, as the page's list sorts them;
  devices can be moved among themselves like a group's.

### Decision

*Decided 2026-12-02 with the user (step F80.1):* 1A, 2A, 3A and 4A. The demo shows several devices beneath its adapter.

### Trade-offs

- With 2A, the Web UI and `proccoli --watch` still show devices only on
  the adapter's page; giving them their own entries later is the same
  filter, in each front end (or option 2B then).
- With 3A, a page open on a device that disconnects goes back to the
  adapter's page, as a page does when its drive is unplugged.

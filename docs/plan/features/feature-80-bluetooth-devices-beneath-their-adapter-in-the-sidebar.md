# Feature 80: Bluetooth devices beneath their adapter in the sidebar

Design note: [design/features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md](../../design/features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md)

*✅ Built in v1.7.0.*

**Asked for (2026-12-02):** "does the side bar group multiple bluetooth devices as separate subentries? if not, log the feature and implement it". It didn't: each adapter had one entry, with its devices listed on its page.

**Goal:** Each connected Bluetooth device gets its own sidebar entry beneath *Bluetooth*, with its battery as the entry's meter and chart, and a page with its battery history.

**Decided:** 2026-12-02: the design note's options 1A, 2A, 3A and 4A; the user asked that the demo include several devices.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F80.1 ✅ | The design note's options settled | The design note reviewed with the user (approved 2026-12-02) |
| F80.2 ✅ | The sidebar nests entries beneath an ordinary page, not only a group page (display-free: `sidebar_groups.py`) | Unit tests: order, nesting, moving, turning it off |
| F80.3 ✅ | A page per connected device, added and removed as the adapter's reading changes; its sidebar summary and battery graph | Unit tests for the summary; a UI smoke test: a device connects, disconnects |
| F80.4 ✅ | *Preferences › Sidebar* lists *Bluetooth* with the groups; the demo's devices nested; a screenshot scene | Settings test; the scene |
| F80.5 ✅ | The user guide, `DESIGN_UML.md`, the sidebar's design section | `make check` |

## Found while doing it

- **Per-device traffic** (asked mid-way, 2026-12-02: "if a progress bar/chart doesn't make sense, there should at least be rx/tx or whatever stats"): not available; the kernel counts per adapter. Each entry now always has a value: the battery, else *Playing* / *Connected* (`BluetoothDevice.playing`, from the audio transport's state, a new field the readings codec carries both ways). The device page has a *State* row.
- **The new default** (`bluetooth` in `sidebar-grouped-kinds`) reaches only people who never changed that setting; others turn it on in Preferences.
- **Screenshot scenes** that pick a page arriving with the first reading tick once first (`tests/ui/shoot.py`).
- `window.py` stayed under 600 lines by putting the wiring in `ui/bluetooth_devices.py`.

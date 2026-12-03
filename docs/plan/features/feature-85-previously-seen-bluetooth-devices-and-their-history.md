# Feature 85: Previously seen Bluetooth devices and their history

Design note: [design/features/feature-85-previously-seen-bluetooth-devices-and-their-history.md](../../design/features/feature-85-previously-seen-bluetooth-devices-and-their-history.md)

*Not started.*

**Asked for (2026-12-03):** "a feature to track and display previously seen bluetooth devices along with their historical measurements (ie. write this to a database)".

**Goal:** every Bluetooth device that has connected is remembered in the history: its name, kind, when it was first and last seen, when it was connected, and its readings (battery, codec). The window shows devices that aren't connected now, and their graphs back as far as the history goes.

**Decided:**
- 2026-12-03: built last, on Features 86 to 89 from Spike 25: Bluetooth devices are parts (no role), so the `bluetooth_device` table becomes the `part` table, and *Previously Connected* uses Feature 89's list (the user, accepting Spike 25).
- 2026-12-03: devices not connected are shown on the Bluetooth page as *Previously Connected*; each device is a device of its own in the history; a device is kept as long as its readings, with *Forget Device* (the user).
- 2026-12-03: the demo and the tests cover several devices connected at once, and the database's side of that (the user).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F85.1 | The recorder reports each connected device as a device of its own (`bluetooth-device-<key>`), with its own history tables: battery, connected, codec | `test_bluetooth.py`: four devices at once, each in its own table; one leaving and coming back; two adapters, one identity; the address never written |
| F85.2 | A `bluetooth_device` table: key, name, kind, icon, first and last seen; written when a device connects and as it changes; a schema migration (version 3) | `test_history_store.py`: the migration from version 2; a device seen twice keeps its first-seen time |
| F85.3 | The old `battery-<key>` lines on the adapter's table copied to each device's table, so history from before stays | the migration test with a version 2 file |
| F85.4 | The protocol and the window's client: the list of known devices, and a device's history when it isn't connected | `test_protocol.py`, `test_remote.py` |
| F85.5 | The demo: a controller that comes and goes, and two devices seen before with a made-up history | `test_demo_machine.py`; `--demo` shows them |
| F85.6 | The Bluetooth page's *Previously Connected* list (*Last Seen*), opening each device's page and graphs | UI smoke tests with several devices; screenshots |
| F85.7 | *Forget Device* (asks the recorder; one transaction); housekeeping drops a device with no readings left | one of several forgotten: only its rows and tables go; 50 devices stay quick |
| F85.8 | `DESIGN_DB.md`, `PROTOCOL.md`, the user guide's Bluetooth section, the export | `make check`, the guide's screenshots |

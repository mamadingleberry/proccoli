# Spike 11: Bluetooth monitoring and metrics

Design note: [design/spikes/spike-11-bluetooth-monitoring-and-metrics.md](../../design/spikes/spike-11-bluetooth-monitoring-and-metrics.md)

*✅ Answered: a Bluetooth page per adapter, in two Features (76, 77).* See *Answer* in the design note.

**Question (2026-12-02):** "add a spike to look into supporting
Bluetooth monitoring and metrics".

**Unblocks:** whether Proccoli gets a Bluetooth page (a sidebar entry per
adapter, perhaps its connected devices), what it shows and records, and
how the recorder reads it: the Feature, or Features, to plan, or a
decision not to.

## Steps

| Step | Look at | How |
|---|---|---|
| I11.1 | What a user would want to see | List candidate readings: adapters (on or off, powered, discoverable), connected devices and their kind (headphones, mouse, phone), battery level, signal strength, bytes sent and received, the audio codec in use; mark which ones change over time and are worth a graph and a history, and which are state for the page only |
| I11.2 | BlueZ over D-Bus (`org.bluez` on the system bus: `Adapter1`, `Device1`, `Battery1`; `RSSI` and `Connected`) | Read the BlueZ API docs for the version on Ubuntu 24.04; try `busctl tree org.bluez` and `busctl introspect` on this machine; check that a user service can read it without administrator rights, and whether it signals changes (`PropertiesChanged`) so nothing polls |
| I11.3 | The kernel side: `/sys/class/bluetooth/`, the HCI device statistics (bytes, ACL/SCO packets, errors: what `hciconfig` printed), `/sys/class/power_supply/` for HID devices' batteries | Read what `SysRoot` could reach without rights; find whether the byte counters need a raw HCI socket or the management API, and what rights that takes |
| I11.4 | Battery levels already shown elsewhere | Check how UPower and Proccoli's *Batteries* group see a Bluetooth mouse or headset, so a device isn't shown twice |
| I11.5 | Audio: codec and bitrate | Check what PipeWire / WirePlumber expose for a Bluetooth audio sink, and whether it's worth it |
| I11.6 | Prior art | How GNOME Settings, Resources, Mission Center, `bluetoothctl` and btop show Bluetooth, if they do |
| I11.7 | Fit with Proccoli's design | Where the readings would come from (`System` for D-Bus, `SysRoot` for `/sys`), how devices that come and go fit the sidebar and the history (Feature 49, stable device identity), what the recorder stores, privacy (device names and addresses in the history and exports), and the test fixtures needed |
| I11.8 | Options and a recommendation | Write them in the design note's *Options*; ask the user to decide |

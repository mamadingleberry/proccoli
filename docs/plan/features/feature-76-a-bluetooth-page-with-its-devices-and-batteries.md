# Feature 76: A Bluetooth page with its devices and batteries

Design note: [design/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md](../../design/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md)

*✅ Built in v1.6.0.*

**Asked for (2026-12-02):** "add a spike to look into supporting Bluetooth monitoring and metrics"; [Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md) recommended a *Bluetooth* page, and the user chose it.

**Goal:** A *Bluetooth* entry in the sidebar for each adapter. Its page shows whether the adapter is on, and lists the connected devices with their kind (headphones, mouse, phone…), battery level and, for audio, the codec in use. You can see how charged your headphones are without leaving Proccoli.

**Decided:** 2026-12-02: the Bluetooth page ([Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md), option 1), built in two parts: this one (state and batteries, no history change), then Feature 77 (the traffic graph and its history). No signal strength: it needs administrator rights.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F76.1 ✅ | The design note's options settled (where the reader lives, how devices that come and go show on the page, which batteries `power_supply` already shows) | The design note reviewed with the user (approved 2026-12-02) |
| F76.2 ✅ | A display-free Bluetooth reader: adapters, connected devices, kind, battery, codec, from BlueZ over D-Bus through `System`, read once a tick | Unit tests on a fake BlueZ object tree in `FakeSystem`: an adapter off, no devices, a headset connecting and leaving, a battery change |
| F76.3 ✅ | The recorder serves the readings to the window; the demo machine gets a made-up adapter and headset | Recorder tests; the demo shows the page |
| F76.4 ✅ | The *Bluetooth* sidebar entry and page; no entry where there's no adapter | A UI smoke test; a screenshot scene |
| F76.5 ✅ | A device whose battery `power_supply` already shows isn't shown twice | A unit test with a HID mouse in both |
| F76.6 ✅ | The user guide's devices page, `DESIGN_UML.md`, `DESIGN_API.md`, `DESIGN_SECURITY.md` (device names and addresses: personal data) | `make check` |

## Found while doing it

- *Default: nothing yet.*

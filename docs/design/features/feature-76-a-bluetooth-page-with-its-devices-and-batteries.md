# Feature 76: A Bluetooth page with its devices and batteries

Plan: [plan/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md](../../plan/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md)

*✅ Built in v1.6.0.*

### Context

Proccoli shows no Bluetooth at all, and a headset's battery isn't shown
anywhere: the *Batteries* group reads only `/sys/class/power_supply`.
[Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md) found that BlueZ (`org.bluez` on the system bus) gives everything
this page needs without administrator rights: `Adapter1` (on, name),
`Device1` (`Connected`, `Icon` for the kind), `Battery1.Percentage` and
`MediaTransport1` (codec, state), all with change signals, so nothing
polls. Signal strength isn't available to an ordinary user.

### Options

Three choices shape the feature.

**1. What the sidebar shows**

| Option | How | For | Against |
|---|---|---|---|
| **A. One entry per adapter** (recommended) | A *Bluetooth* entry (in the *Network* section); its page shows whether the adapter is on and lists the connected devices: name, kind, battery, codec | One place to look; most machines have one adapter, so one entry; devices that come and go change a list, not the sidebar | A device's battery isn't graphed (no history until Feature 77) |
| B. One entry per connected device | Each connected device gets its own entry, in a *Bluetooth* group | A page and a graph per headset | The sidebar changes each time a mouse sleeps or headphones go back in their case; many entries with one number each |
| C. Only batteries | Bluetooth devices' batteries join the *Batteries* group | Smallest change | No adapter state, no codec, nowhere for Feature 77's traffic graph |

**2. How the recorder reads BlueZ**

| Option | How | For | Against |
|---|---|---|---|
| **A. One `GetManagedObjects` per tick** (recommended) | A new `System` part, `Bluetooth.bluez_objects()`, makes the call (no auto-start, a short time-out); a display-free `devices/bluetooth.py` turns the object tree into adapters and devices | Works like every other monitor (sample on the tick); one small call a second; tests hand `FakeSystem` an object tree | Changes show up to one tick late; a call even when nothing changed |
| B. Follow `PropertiesChanged` and `InterfacesAdded` | Subscribe once; keep a model up to date | No polling | A model to keep in step with signals, harder to test, and nothing to gain at one reading a second |

**3. How a list of devices reaches the window**

The readings protocol's `state` holds only numbers, strings and booleans.

| Option | How | For | Against |
|---|---|---|---|
| **A. Protocol 1.2: `state` may hold a list of flat records** (recommended) | `state.devices`: `[{"name", "kind", "battery", "codec"}]`, each value a number, string, boolean or null | Readable by any reader; a minor version, so older readers ignore it | A protocol change to document and test |
| B. Flattened keys | `device-1-name`, `device-1-battery`, … | No protocol change | Awkward for every reader; the numbering shifts as devices come and go |

### Decision

*Decided 2026-12-02 with the user (step F76.1):* 1A, 2A and 3A.

- **The device:** `DeviceKind.BLUETOOTH`, one per adapter (`bluetooth-hci0`), found by a `BluetoothDiscoverer` with `rescan = True` (a USB adapter can come and go), only when `org.bluez` owns its name. No adapter: no entry.
- **The reading:** a `BluetoothSnapshot` with the adapter's `powered` and `discoverable`, and its connected devices (`BluetoothDevice`: name, kind, battery, codec). The sidebar shows *Off*, *On* or *2 connected*, and the lowest battery. Nothing is graphed or recorded yet (Feature 77 adds the traffic graph).
- **Kinds** from `Device1.Icon`, in users' words: *Headphones*, *Headset*, *Speaker*, *Mouse*, *Keyboard*, *Game Controller*, *Phone*, *Computer*; anything else is *Device*.
- **Batteries:** `Battery1.Percentage` when BlueZ has it; otherwise a `power_supply` entry with scope `Device` whose name holds the device's address (a classic HID mouse). The *Batteries* group already skips scope `Device`, so no battery shows twice.
- **Codec** from the device's `MediaTransport1` (`Codec` 0 *SBC*, 2 *AAC*, 0xFF vendor codecs by their vendor ID: *aptX*, *LDAC*), whenever the device has an audio connection, playing or not.
- **Privacy:** no addresses leave the recorder (not in readings, properties or exports); device names do, as the window already shows other personal names (Wi-Fi networks).

### Trade-offs

- One call to `org.bluez` a second, even with nothing connected; it's the same cost as a NetworkManager lookup.
- Without history, the page shows only the present; Feature 77 adds traffic history, and battery history can follow there.
- `state` carrying a list makes protocol 1.2; readers of 1.1 keep working, as a minor version promises.

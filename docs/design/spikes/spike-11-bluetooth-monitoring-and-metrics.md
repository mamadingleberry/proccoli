# Spike 11: Bluetooth monitoring and metrics

Plan: [plan/spikes/spike-11-bluetooth-monitoring-and-metrics.md](../../plan/spikes/spike-11-bluetooth-monitoring-and-metrics.md)

*✅ Answered: a Bluetooth page per adapter, in two Features (76, 77).*

## Looked at

- This machine (Ubuntu 24.04, BlueZ 5.72, one USB adapter, a paired
  headset connected): `busctl tree` / `introspect org.bluez`,
  `/sys/class/bluetooth/`, `hciconfig -a`, `upower -d`, `pactl`, and a
  Python trial of the adapter counters. First-hand; one adapter and one
  connected device, so other hardware may differ.
- [BlueZ's mgmt API (mgmt.7, Ubuntu manpages)](https://manpages.ubuntu.com/manpages/questing/man7/mgmt.7.html)
  and the [kernel's `net/bluetooth/mgmt.c`](https://android.googlesource.com/kernel/common/+/b10dd066ea063/net/bluetooth/mgmt.c):
  the commands an unprivileged socket may send (`mgmt_untrusted_commands`).
  Primary sources; the kernel copy is an Android mirror of mainline.
- [The mgmt API text in BlueZ 5.2](https://kernel.googlesource.com/pub/scm/bluetooth/bluez/+/5.2/doc/mgmt-api.txt):
  *Get Connection Information* (RSSI, TX power). Primary, but old.
- [It's FOSS on Mission Center](https://itsfoss.com/news/mission-center/)
  and [Linux Magazine's system-monitor roundup (2025)](https://www.linux-magazine.com/Online/Features/System-Monitoring):
  what other monitors cover. Secondary; none shows Bluetooth.
- Proccoli's `src/proccoli/devices/battery.py`: the *Batteries* group
  reads only `/sys/class/power_supply` (type `Battery`).

## Findings

**What can be read without administrator rights** (all tried here as an
ordinary user):

| Reading | Where from | Changes over time? | Notes |
|---|---|---|---|
| Adapter on/off, discoverable, discovering, name, version | BlueZ `org.bluez.Adapter1` (system bus) | state | `PropertiesChanged` signals, no polling |
| Paired and connected devices, their kind (`Icon`: `audio-headset`, `input-mouse`, `phone`…) | `org.bluez.Device1` | state | `Connected` emits changes; devices come and go |
| A device's battery level | `org.bluez.Battery1.Percentage` | slowly | worked for the headset (UPower mirrors the same value as a `headset_…` device) |
| Audio link: codec, state (idle/active), delay, volume | `org.bluez.MediaTransport1` on the device's `fdN` | state | `Codec` 0 is SBC; `Configuration` has the bitpool |
| Bytes and packets sent and received, errors, per adapter | the `HCIGETDEVINFO` ioctl on a raw HCI socket (what `hciconfig -a` prints) | yes: a rate graph | Python's `socket.AF_BLUETOOTH` / `BTPROTO_HCI` and `fcntl.ioctl` read it, no rights needed; counters are per adapter, not per device |

**What needs rights, or isn't there:**

- **Signal strength of a connected device:** `Device1.RSSI` is empty
  while connected (BlueZ fills it only while scanning). The mgmt
  *Get Connection Information* command gives it, but it isn't on the
  kernel's untrusted list, so it needs administrator rights
  (`CAP_NET_ADMIN`); `btmgmt` hung here as an ordinary user.
- **Per-device traffic:** the kernel counts per adapter only.
- `/sys/class/bluetooth/hciN` has no counters (only `power`, `rfkill`,
  `uevent`); `/sys/kernel/debug/bluetooth` is root-only.

**Batteries:** the *Batteries* group reads `/sys/class/power_supply`, so
a Bluetooth headset's battery isn't shown anywhere in Proccoli today
(HID devices like some mice do appear there as `hid-…-battery`, and would
then show twice if the Bluetooth page showed them too).

**Prior art:** neither GNOME's Resources nor Mission Center shows
Bluetooth; GNOME Settings lists devices (Bluetooth panel) and shows their
batteries (Power panel, through UPower). A Bluetooth page would be new
ground for a monitor.

**Fit with Proccoli's design:**

- BlueZ is D-Bus, so it goes through `System` (faked by `FakeSystem`);
  the HCI ioctl is neither `/proc` nor `/sys`, so it needs a new
  `System` method (one call, easy to fake), not `SysRoot`.
- The recorder already uses the system bus; the whole-machine recorder
  (Feature 25) runs as its own user, and BlueZ's default policy appears
  to allow any user to read; to check on a clean 24.04 install.
- Devices that connect and disconnect need stable identity in the
  history: Feature 49. The device address is the natural key, but it's
  personal data: it shouldn't be shown in exports or the Web UI by
  default.
- Low cost: everything but the byte counters arrives by signal; the
  counters are one ioctl per tick per adapter.
- Tests: a fake BlueZ object tree for `FakeSystem`, and a recorded
  `hci_dev_info` buffer for the counters; the demo machine gets a made-up
  adapter and headset.

## Options

| Option | For | Against |
|---|---|---|
| **1 (recommended): a *Bluetooth* page per adapter.** A sidebar entry per adapter with a graph of data sent and received (the HCI counters), its state, and its connected devices (kind, battery, audio codec); the recorder keeps the traffic and each device's battery level | Everything in it reads without rights; fits the seams; new among monitors; one graph and a device list match the other pages | Needs Feature 49's stable identity for devices that come and go; per-adapter traffic only; no signal strength |
| **2: Bluetooth batteries only.** Add connected devices' battery levels to the *Batteries* group (from BlueZ, skipping any already in `power_supply`) | Small; answers the most common question ("how charged are my headphones?") | No traffic or state; a battery with no Bluetooth context |
| **3: Option 1 plus signal strength** through the existing helper with administrator rights | The one reading people ask for when audio drops out | A new privileged command, a password prompt, and a larger security surface for one number; polling the mgmt socket |
| **4: Not now** | No new work | Leaves the headset battery invisible |

**Recommendation:** Option 1, built as two Features: first the device
list and batteries (state only, no history change), then the traffic
graph and its history (after Feature 49, or with a simple address-keyed
identity it can later replace). Leave signal strength out.

## Answer

2026-12-02: the user chose option 1, the *Bluetooth* page, as recommended, with no signal strength. It led to [Feature 76: A Bluetooth page with its devices and batteries](../features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md) and [Feature 77: Bluetooth traffic graph and history](../features/feature-77-bluetooth-traffic-graph-and-history.md).

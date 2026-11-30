# Feature 44: One recorder client for every reader

Design note: [design/features/feature-44-one-recorder-client-for-every-reader.md](../../design/features/feature-44-one-recorder-client-for-every-reader.md)

*In progress.* A refactor proposed on 2026-11-29 from a survey of the code; F44.1, F44.3 and F44.4 built on 2026-11-30 (the D-Bus transport of F44.2 with them); the SSH transport comes with Feature 17, F44.5 with Feature 25.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium. **Depends on:** Feature 43 (it reads the documented messages). **Helps:** Features 16, 17 and 25 (system bus), 48.

**Why (what the survey found):**

- Two D-Bus clients of the recorder do the same work: `devices/remote.py` (the window's `RemoteDeviceManager`) and `watch/client.py` (`WatchClient`). Each watches the bus name, calls `Devices()` and `Subscribe`, subscribes to `Readings`, `DeviceAdded` and `DeviceRemoved`, and handles the recorder starting and stopping.
- The Web GUI's server (Feature 16, step F16.2) would be a third copy, and Feature 25 puts the recorder on the *system* bus, which every copy would have to learn.
- Feature 17 reads other machines through `ssh HOST proccoli --watch --json`: the same messages from a byte stream instead of D-Bus, so the client needs more than one way in.

**Goal:** One GLib-only `RecorderClient` (no Gtk) that finds the recorder, subscribes, follows devices coming and going, and reports the recorder starting and stopping, over a transport chosen when it's built: the session bus, the system bus (Feature 25), or a JSON-lines stream (Feature 17). The window's `RemoteDeviceManager`, `--watch` and the web server are thin layers on it.

## Steps

| Step | Create / change | Test |
|---|---|---|
| ✅ F44.1 | `client/recorder.py`: `RecorderClient` with callbacks (devices, readings, added, removed, gone) over a `Transport` | On `Gio.TestDBus` with a real recorder service: the same callbacks `WatchClient`'s tests expect |
| F44.2 (D-Bus ✅; `JsonLines` with Feature 17) | `client/transports.py`: `SessionBus`, `SystemBus`, `JsonLines` (a stream through `System`'s stream reader) | Each transport against a fake recorder; the stream one from a recorded transcript |
| ✅ F44.3 | `watch/client.py` built on it | The existing `--watch` tests unchanged |
| ✅ F44.4 | `devices/remote.py` built on it: monitors and pages only | The existing window tests unchanged |
| F44.5 | Choosing the transport: the system bus when the machine recorder serves (Feature 25), otherwise the session bus | Unit with both names on test buses |

**Risks and open points:**

- The window's client also calls `Retry`, `Flush` and `Detail`; those stay on the D-Bus transport only, or become messages every transport supports. *Decided 2026-11-30: D-Bus only, through `RecorderClient.call` and `DBusTransport.call_with_fd`.*

**Asked for (2026-11-30):** "Feature 44: one client" (the user's *What next?*), with "D-Bus now, SSH later" and "Build now" (a temporary callback for an old recorder's readings).

## Built (2026-11-30)

- F44.1: `src/proccoli/client/recorder.py`, `RecorderClient`: `on_devices`, `on_message`, `on_status` (why, as one of five reasons) and, until the old form is retired, `on_old_readings`; `tests/test_client.py`.
- F44.2 (D-Bus part): `src/proccoli/client/transports.py`, `Transport` and `DBusTransport` (one class for both buses: `bus=`; `call_with_fd` for `AttachDetail`). No `JsonLines` yet: nothing reads it before Feature 17.
- F44.3: `WatchClient` on it, same interface; it now sends `Unsubscribe` when it stops.
- F44.4: `RemoteDeviceManager` on it, same interface; its old-form readings come through `on_old_readings`, which goes when the old form is retired (Feature 43, F43.5).

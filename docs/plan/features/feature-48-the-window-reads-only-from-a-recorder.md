# Feature 48: The window reads only from a recorder

Design note: [design/features/feature-48-the-window-reads-only-from-a-recorder.md](../../design/features/feature-48-the-window-reads-only-from-a-recorder.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Large. **Depends on:** Features 44 and 47. **Helps:** The window's simplicity and tests; Feature 16 (the same demo for the Web GUI).

**Why (what the survey found):**

- `context.build_context()` has two ways to give the window its devices: `RemoteDeviceManager` (real use) and a local `DeviceManager` (`--demo` and tests), with demo discoverers registered on it. So the window carries code paths (local monitors, a history writer, the take-over) that real use never takes.
- `--demo` runs made-up devices inside the window, so the recorder, `--watch` and the Web GUI can't show the demo, and the demo doesn't test the D-Bus path that real use depends on.

**Goal:** The window has one source of readings: a recorder. `--demo` starts a demo recorder on a private bus name; tests start an in-process recorder on a test bus. The local `DeviceManager` and the window's writer mode go.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F48.1 | `proccoli --demo`: the recorder with the demo devices, on its own bus name, writing a throwaway history | `--watch --demo` shows the demo devices |
| F48.2 | `proccoli-gui --demo` starts or finds the demo recorder and reads it | The demo screenshots unchanged |
| F48.3 | A test fixture: an in-process recorder on `Gio.TestDBus` with fixture devices | The window tests on it; their run time measured against today's |
| F48.4 | Remove the window's local-device path from `build_context()` | `tests/test_static.py`: `ui/` never creates a `DeviceManager` |

**Risks and open points:**

- Test speed: a D-Bus round trip per update is slower than calling monitors directly; the fixture may need a synchronous mode.
- Large: it touches most window tests.

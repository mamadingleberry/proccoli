# Feature 43: A versioned readings protocol

Design note: [design/features/feature-43-a-versioned-readings-protocol.md](../../design/features/feature-43-a-versioned-readings-protocol.md)

*✅ Built (2026-12-04); in Unreleased.* A refactor proposed on 2026-11-29 from a survey of the code. F43.1–F43.4 built on 2026-11-30 (the protocol, `--watch`, the browser view and the window, protocol 1.1) and released in v1.4.0; F43.5 (retiring the old form) built on 2026-12-04.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium to large. **Depends on:** nothing. **Helps:** Features 16 and 17 (the Web GUI reads it in JavaScript; the hub reads it from other machines over SSH), 44, 48.

**Why (what the survey found):**

- The recorder sends each reading as Python dataclasses turned into JSON with their class names: `{"__type__": "CpuSnapshot", ...}` (`devices/snapshot_codec.py`, `encode` and `decode`). The window decodes them back into the same classes, so the wire format is whatever the classes look like today.
- `proccoli --watch` doesn't load those classes (they cost too much memory on a small computer), so it picks `usage`, `usage_text` and `detail_text` out of the JSON by hand (`watch/client.py`, `Reading.from_json`). Every new reader would do the same, and nothing says which fields are promised.
- The Web GUI (Feature 16) reads the same payloads in JavaScript, which can't share the Python classes. Feature 17 streams them from *another machine* over SSH, which may run a different Proccoli version: a renamed field or class would break the hub with no warning.
- Nothing in the payload says which version of the format it is.

**Goal:** One documented, versioned format for devices and readings that any reader can use without Proccoli's classes: a small common part every device has (id, kind, name, usage, usage text, detail text, time), each kind's readings as named values with units, and a version number readers check. D-Bus becomes one way to carry it; SSH (JSON lines) and Server-Sent Events carry the same messages unchanged.

**Chosen by the user (2026-11-30):** the GPU Details samples stay an internal extension; the recorder sends both forms for one release; this round builds F43.1–F43.3; the schema checks use `python3-jsonschema` (tests and CI only).

## Steps

| Step | Create / change | Test |
|---|---|---|
| ✅ F43.1 | `docs/design/PROTOCOL.md`: the messages (`devices`, `readings`, `device-added`, `device-removed`, `status`), the common fields, each kind's values, and the version rule (readers accept the same major version and ignore unknown fields) | A JSON Schema per message in `data/protocol/`; `tests/test_protocol.py` validates real payloads from every device kind against it |
| ✅ F43.2 | `protocol/` (display-free, no device classes): `encode_reading(snapshot)` from each snapshot to the documented form, and light reader types for clients | Round trip for every snapshot type; `--watch`'s reader built only from the documented fields |
| ✅ F43.3 | `metrics_service`: a `protocol` field in `Status()`; `Readings` carries the new form; the old form kept one release for a window older than its recorder | A client of each version against a recorder of the other, on `Gio.TestDBus` |
| ✅ F43.4 | The window's pages read the documented form through `devices/remote.py` (the snapshot classes stay inside the recorder) | The page smoke tests, fed from recorded protocol messages |
| ✅ F43.5 | Retire the old form: `Devices`, `Subscribe`, the old signals, the client's fallback (option 1 chosen: [design note](../../design/features/feature-43-a-versioned-readings-protocol.md#retiring-the-old-form-f435)) | `tests/test_static.py` and the bus tests: no old calls or signals |

**Risks and open points:**

- The window's GPU Details pages use rich detail samples (engines, clients); those need their own documented message, or stay an internal, unversioned extension that only the window reads.
- One release of carrying both forms, so a newer window can talk to an older recorder during an upgrade.

## Built (2026-11-30)

- F43.1: [PROTOCOL.md](../../design/PROTOCOL.md) and `data/protocol/proccoli-protocol-1.schema.json` (one schema for every message, checked by `tests/test_protocol.py` against both fixture machines' messages: processor, memory, graphics, drives, network).
- F43.2: `src/proccoli/protocol/` (`messages.py`, `reader.py`) and `Monitor.message_reading`.
- F43.3: `Describe`, `Listen` and the `Message` signal next to the old calls (not a changed `Readings`, so the window needs nothing); `Status` carries `protocol`. `--watch` and the browser view read only the protocol, falling back to the old form with an older recorder; tested against both on a private bus.
- CI installs `python3-jsonschema` so the schema tests run there.
- F43.4: protocol 1.1 (a reading's `state`); Proccoli's own `x-proccoli` and `x-proccoli-gpu` fields; `devices/from_protocol.py`; the window on `Describe`/`Listen`/`Message`, with the old form as its fallback.
- F43.5 (2026-12-04): the old form removed: `Devices`, `Subscribe`, the `Readings`, `DeviceAdded` and `DeviceRemoved` signals, the per-subscriber forms, the client's fallback, `from_old_devices`/`from_old_readings`, `RemoteMonitor.feed` and `Monitor.reading`. A recorder older than the protocol is unreadable: the client logs a warning and every reader says to update Proccoli. `tests/test_static.py` `OneRecorderProtocolTest` and `tests/test_protocol.py` `test_the_old_calls_and_signals_are_gone` check nothing old is left.

# Feature 43: A versioned readings protocol

Design note: [design/features/feature-43-a-versioned-readings-protocol.md](../../design/features/feature-43-a-versioned-readings-protocol.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium to large. **Depends on:** nothing. **Helps:** Features 16 and 17 (the Web GUI reads it in JavaScript; the hub reads it from other machines over SSH), 44, 48.

**Why (what the survey found):**

- The recorder sends each reading as Python dataclasses turned into JSON with their class names: `{"__type__": "CpuSnapshot", ...}` (`devices/snapshot_codec.py`, `encode` and `decode`). The window decodes them back into the same classes, so the wire format is whatever the classes look like today.
- `proccoli --watch` doesn't load those classes (they cost too much memory on a small computer), so it picks `usage`, `usage_text` and `detail_text` out of the JSON by hand (`watch/client.py`, `Reading.from_json`). Every new reader would do the same, and nothing says which fields are promised.
- The Web GUI (Feature 16) reads the same payloads in JavaScript, which can't share the Python classes. Feature 17 streams them from *another machine* over SSH, which may run a different Proccoli version: a renamed field or class would break the hub with no warning.
- Nothing in the payload says which version of the format it is.

**Goal:** One documented, versioned format for devices and readings that any reader can use without Proccoli's classes: a small common part every device has (id, kind, name, usage, usage text, detail text, time), each kind's readings as named values with units, and a version number readers check. D-Bus becomes one way to carry it; SSH (JSON lines) and Server-Sent Events carry the same messages unchanged.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F43.1 | `docs/design/PROTOCOL.md`: the messages (`devices`, `readings`, `device-added`, `device-removed`, `status`), the common fields, each kind's values, and the version rule (readers accept the same major version and ignore unknown fields) | A JSON Schema per message in `data/protocol/`; `tests/test_protocol.py` validates real payloads from every device kind against it |
| F43.2 | `protocol/` (display-free, no device classes): `encode_reading(snapshot)` from each snapshot to the documented form, and light reader types for clients | Round trip for every snapshot type; `--watch`'s reader built only from the documented fields |
| F43.3 | `metrics_service`: a `protocol` field in `Status()`; `Readings` carries the new form; the old form kept one release for a window older than its recorder | A client of each version against a recorder of the other, on `Gio.TestDBus` |
| F43.4 | The window's pages read the documented form through `devices/remote.py` (the snapshot classes stay inside the recorder) | The page smoke tests, fed from recorded protocol messages |
| F43.5 | Retire `snapshot_codec`'s class tags | `tests/test_static.py`: no `__type__` outside the recorder |

**Risks and open points:**

- The window's GPU Details pages use rich detail samples (engines, clients); those need their own documented message, or stay an internal, unversioned extension that only the window reads.
- One release of carrying both forms, so a newer window can talk to an older recorder during an upgrade.

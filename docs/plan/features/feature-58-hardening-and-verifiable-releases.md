# Feature 58: Hardening and verifiable releases

Design note: [design/features/feature-58-hardening-and-verifiable-releases.md](../../design/features/feature-58-hardening-and-verifiable-releases.md)

*✅ Built; in v0.10.0.*

**Asked for (2026-11-29):** "do the medium and low hardening items",
after [Investigation 2](../investigations/investigation-02-security-a-second-review-beyond-root.md) (N4–N6) and
[Investigation 1](../investigations/investigation-01-security-root-sudo-and-privilege-escalation.md) (S5–S7). N1–N3 are Bugs 33 and 34.

**Goal:** what's left of both reviews: an untrusted history file,
kept authorisations, control characters, the machine unit's sandbox,
checkable releases, and limits for the machine recorder's callers.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F58.1 | N4: `PRAGMA trusted_schema = OFF` on every history connection | `TrustedSchemaTest` (`tests/test_hardening.py`) |
| F58.2 | N5: the `processes` action (every process's I/O) asks every time | `test_every_helper_subcommand_has_an_action` |
| F58.3 | N6: `core/textsafe.py` (`printable`, `single_line`); the log formatter and `--watch --plain` use them | `PrintableTest`, `LogFormatTest`, `PlainWatchTest` |
| F58.4 | S5: the machine unit: no capabilities, `RestrictNamespaces`, `SystemCallFilter=@system-service`, `RestrictAddressFamilies=AF_UNIX AF_NETLINK`, `RemoveIPC`, `ProtectProc=invisible`, `MemoryMax=512M` | `test_the_machine_recorder_and_its_unit`; `test_the_machine_unit_scores_well` (`systemd-analyze security` under 4: it's 1.5, was 6.7) |
| F58.5 | S6: `build-deb.sh` writes `dist/proccoli_X.Y.Z_SHA256SUMS`; the release attaches it, signs the tag when a key is set; the README and the user guide say how to check | `test_checksums_for_every_package`; `tests/test_meta.py` checks the file's name follows the version |
| F58.6 | S7: on the system bus, at most 64 subscribers and one `Retry` per caller per 10 s | `MachineCallerLimitsTest`; `test_on_the_system_bus_readers_and_retries_are_limited` |

## Found while doing it

- **The sandbox, run:** under a user `systemd-run` with the system-call
  filter, the socket families, `RestrictNamespaces`, `NoNewPrivileges`
  and `MemoryMax`, `proccoli --system --once` found the same 8 devices
  and 52 readings as without them (NVIDIA's tool included). The options a
  user manager can't apply (`ProtectProc`, `ProtectSystem`, the empty
  capability set) were checked only by `systemd-analyze verify` and
  `security`, not on a running system unit.
- `DevicePolicy` was left open: the GPU tools open `/dev/dri` and
  NVIDIA's devices, and an allow-list would need checking on each vendor.

**Cost:** Bugs 33–34 and Feature 58, done together: 11.6 min; 54 model calls; 47,951 output tokens, 60,125 new input tokens, 37,628,538 cached input tokens re-read; ~$8.97 at API prices (all three).

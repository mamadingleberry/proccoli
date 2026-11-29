# Feature 58: Hardening and verifiable releases

Plan: [plan/features/feature-58-hardening-and-verifiable-releases.md](../../plan/features/feature-58-hardening-and-verifiable-releases.md)

*✅ Built; in v0.10.0.*

The remaining findings of [Investigation 1](../investigations/investigation-01-security-root-sudo-and-privilege-escalation.md) (S5–S7) and
[Investigation 2](../investigations/investigation-02-security-a-second-review-beyond-root.md) (N4–N6), each closed where it starts:

| Finding | Where | Now |
|---|---|---|
| N4: a history another user wrote | `HistoryDb` | `trusted_schema=OFF`: its schema can't call functions |
| N5: kept authorisation for every process's I/O | the polkit policy | `processes` is `auth_admin`; only `dmidecode` and `gpu-top` (fixed arguments, nothing written) keep it |
| N6: control characters to terminals and logs | `core/textsafe.py`, `UtcFormatter`, `watch.client.emit_line` | shown as `\xNN`; `--plain` lines are one line |
| S5: the machine unit's sandbox | `data/proccoli-system.service` | exposure 1.5 (was 6.7) |
| S6: checkable packages | `packaging/build-deb.sh`, the release steps | `SHA256SUMS` with every build and release; signed tags when a key is set |
| S7: the machine recorder's callers | `MetricsService` (system bus only) | 64 subscribers at most; `Retry` once per caller per 10 s (`CallLimiter`) |

### Trade-offs

- `MemoryMax=512M` stops a runaway recorder; it's ten times what it uses.
- The `processes` stream (the I/O columns) asks for the password each time
  it starts.

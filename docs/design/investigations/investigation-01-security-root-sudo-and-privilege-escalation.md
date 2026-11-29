# Investigation 1: Security: root, sudo and privilege escalation

Plan: [plan/investigations/investigation-01-security-root-sudo-and-privilege-escalation.md](../../plan/investigations/investigation-01-security-root-sudo-and-privilege-escalation.md)

*✅ Answered: fix the High and Medium findings (Bugs 30–32); the Low ones stay proposed.*

## Looked at

- The code (as of v0.9.0 plus [Feature 25](../features/feature-25-a-recorder-for-the-whole-machine.md)):
  `src/proccoli/helper/proccoli_helper.py`, `data/io.github.mamadingleberry.Proccoli.policy`,
  `core/privileged.py`, `core/trust.py`, `core/runner.py`,
  `gpu/intel_gpu_top/backend.py`, `core/jsonstream.py`, `metrics_service.py`,
  `data/proccoli-system.service`, `data/dbus-system.conf.in`,
  `packaging/install.sh`, `packaging/build-deb.sh`. Primary: it's what runs.
- [polkit(8)](https://www.freedesktop.org/software/polkit/docs/latest/polkit.8.html)
  and [pkexec(1)](https://www.freedesktop.org/software/polkit/docs/latest/pkexec.1.html):
  `auth_admin_keep`, `org.freedesktop.policykit.exec.path`. Authoritative
  for what the files mean; *how* polkitd keys a kept authorisation is not
  spelled out there, hence plan step I1.5.
- [systemd.exec(5)](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
  and `systemd-analyze security --offline=yes` (systemd 255 here):
  authoritative for the sandboxing options and their score.
- [dbus-daemon(1)](https://dbus.freedesktop.org/doc/dbus-daemon.1.html),
  the `<policy>` rules: authoritative.
- The `senior-security` skill's `secret_scanner.py` over the repository:
  0 findings at high severity and above (pattern-based; a clean result
  means none of its 20+ patterns matched, not that nothing is there).

## Trust boundaries

```mermaid
flowchart LR
    subgraph User["A person's session (their uid)"]
        W["proccoli-gui"]
        R["proccoli (recorder)"]
        X["any other program they run"]
    end
    subgraph Root["root"]
        PK["pkexec + polkitd"]
        H["proccoli-helper<br/>signal, renice, affinity,<br/>dmidecode, processes, gpu-top"]
        IGT["intel_gpu_top<br/>(fallback action)"]
    end
    subgraph Machine["proccoli system user (optional)"]
        M["proccoli --system"]
        DB[("/var/lib/proccoli<br/>0750, group proccoli")]
    end
    W -- "pkexec helper …" --> PK --> H
    X -. "pkexec helper … (kept authorisation?)" .-> PK
    X -. "pkexec /usr/bin/intel_gpu_top -o …" .-> PK --> IGT
    W -- "AttachDetail(fd)" --> R
    W -- "system bus: group proccoli" --> M
    X -. "group member: AttachDetail(any fd)" .-> M
    M --> DB
```

The person's own programs share one trust domain (a program they run can
already read their history and talk to their recorder). The boundaries
that matter are **the person → root** (pkexec) and **a group member →
the machine recorder** (system bus).

## Findings

Severity: High / Medium / Low, from damage and how easy it is (DREAD,
rounded). Each says what an attacker needs.

| # | Finding | Needs | Severity |
|---|---|---|---|
| S1 | **The `intel-gpu-top` fallback action runs `/usr/bin/intel_gpu_top` as root with any arguments.** It exists only for helpers older than protocol 3. Any program the person runs can call `pkexec /usr/bin/intel_gpu_top -o /some/root/file …`; polkit shows *Proccoli's* message, so a person who trusts Proccoli types their password, and the program gets root file writes (for example a line in `/etc/ld.so.preload`): full root. | Code running as the person, and them typing the password | **High** |
| S2 | **`auth_admin_keep` on `signal`, `renice` and `affinity`.** After one password, for about five minutes, kill, stop or renice **any** process, root's included, without asking again. If polkitd keys the kept authorisation by session (to verify, I1.5), any other program in the session can do it too. Bounded: no code runs as root, no files are written. | Code running as the person, within five minutes of a password | Medium |
| S3 | **Bare PIDs are still accepted** (helper protocol 1). With `PID@STARTTIME` the helper checks it's the same process through a pidfd; a bare PID can hit a reused PID. The window always sends start times; only old callers need bare PIDs. | A PID reused during the prompt | Medium (with S2: Low otherwise) |
| S4 | **The machine recorder trusts any group member's `AttachDetail` stream.** `JsonStreamParser` keeps an unbounded buffer and re-parses all of it on each read: a stream that opens `{` and never closes it grows memory and CPU without limit (the recorder's `MemoryMax` isn't set). The stream can also forge GPU readings into the history every member sees. | Membership of the `proccoli` group | Medium |
| S5 | **The machine unit's sandbox scores 6.7 (MEDIUM).** Missing: an empty `CapabilityBoundingSet=`, `RestrictNamespaces=`, `SystemCallArchitectures=native`, `SystemCallFilter=@system-service`, `RestrictAddressFamilies=`, `RemoveIPC=`, `ProtectProc=invisible`, a device allow-list, `MemoryMax=`. It runs as an unprivileged user, so this limits what a bug in it could reach, not what it can do now. | A code-execution bug in the recorder | Low |
| S6 | **`sudo` on files the person can change.** The docs' `sudo packaging/install.sh` and `sudo apt install ./dist/*.deb` (packages built from a checkout) run, as root, scripts in a folder the person's account can write: malware running as them can change them first. Standard for building from source; the release `.deb`s have no published checksums and the tags aren't signed. | Code running as the person, before an admin runs the install | Low |
| S7 | **Group members can call `Retry` and `Subscribe` without limit** on the machine recorder: rescans and one signal per subscription per update. | Group membership | Low |
| S8 | The `processes` action gives the person every process's I/O counters as root sees them (approved by password, kept five minutes). By design. | — | Info |

### Done right (keep)

- The helper: `#!/usr/bin/python3 -I`, no Proccoli imports, no shell,
  every argument checked (ASCII digits, ranges, `cardN`), PID 1 and itself
  refused, signals through a **pidfd** after checking the start time,
  `gpu-top` with fixed arguments (no `-o`) and stopped when nobody reads.
- `core/trust.py`: only programs that root alone can change (the file and
  every folder above it, symlinks resolved) are ever run through pkexec;
  `PATH` is never used for them. The policy pins the helper's path
  (`exec.path`).
- No `sudo`, setuid or file capabilities in the code; the recorders
  never elevate (`Profile.metrics()`: `gpu_elevate=False`).
- A person's history and logs: `0600` in a `0700` folder. The machine's:
  `0640` in `0750`, `UMask=0027`, a fixed system user with `nologin`, its
  name ownable only by that user, its readings sent to subscribers only.
- No secrets in the repository (I1.4).

## Options

| Fix | For | Against |
|---|---|---|
| **S1:** remove the `intel-gpu-top` action and the code that falls back to running `intel_gpu_top` directly | Closes the one path from a password prompt to arbitrary root writes | A mismatched install (an old helper) loses Intel Details until reinstalled; *Needs Reinstalling* already covers mismatches |
| **S2:** `auth_admin` (ask every time) for `signal`, `renice`, `affinity`; keep `auth_admin_keep` for the read-only ones | A kept password never acts on other processes | A password per action on processes the person doesn't own |
| **S2, alt.:** the helper refuses targets owned by root or system users (uid < 1000) | Keeps the convenience for the person's own processes | Can't stop a runaway system service from Proccoli |
| **S3:** the helper refuses bare PIDs (protocol 4) | No PID reuse at all | None in practice (the window sends start times) |
| **S4:** cap the parser's buffer (for example 1 MiB; drop the stream past it); on the system bus allow `AttachDetail` to root only (a `send_member` rule) | No unbounded memory; no forged readings in the shared history | The machine recorder records Intel per-engine details only if root starts them |
| **S5:** add the missing options, with `DeviceAllow` for `/dev/dri` and NVIDIA's devices, and `MemoryMax=`; re-score | Score well under 4 | Each option needs checking against the GPU tools |
| **S6:** publish `SHA256SUMS` with each release and sign the tags; the docs prefer the release `.deb`s to `sudo install.sh` | People can check what they install as root | A release step more |
| **S7:** rate-limit `Retry` per caller | Bounds the nuisance | Small |

## Recommendation

Fix **S1** now (a bug: high, and the fix is mostly deletion), **S4**'s
buffer cap and system-bus rule (a bug), and **S2 + S3** together (a bug:
ask every time for actions on processes, and refuse bare PIDs). Do
**S5** and **S6** as a feature (*Hardening and verifiable releases*), and
S7 with S4. Verify I1.5 on Ubuntu 24.04 either way; it decides how urgent
S2 is.

For the **Web UI**: an HTTP server is a new boundary (the network, and
every local user and web page). Its design should require: listen on
localhost only (Feature 16) with a per-session token; check `Host` and
`Origin` (DNS rebinding, cross-site requests); read-only (never the
helper, never `Retry` or `AttachDetail`); run as the person or the
`proccoli` user, never root; TLS and a pairing token for the local
network (Feature 17).

## Answer

**Decided (2026-11-29):** "Fix the High and Medium ones". Fixed:

- S1: [Bug 30](../bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md)
  (the action and the direct root fallback removed).
- S2 and S3: [Bug 31](../bugs/bug-31-one-password-acts-on-any-process-for-minutes.md)
  (ask every time for actions on processes; the helper refuses bare PIDs).
- S4: [Bug 32](../bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)
  (a 1 MiB cap on stream objects; `AttachDetail` root-only on the system
  bus, in the policy and in the recorder).

S5, S6 and S7 (Low) were done later, after
[Investigation 2](investigation-02-security-a-second-review-beyond-root.md), in
[Feature 58](../features/feature-58-hardening-and-verifiable-releases.md). I1.5 (how polkit keys a
kept authorisation) no longer decides anything: no action on processes
is kept now.

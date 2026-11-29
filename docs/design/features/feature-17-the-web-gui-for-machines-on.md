# Feature 17: The Web GUI for machines on the local network (brainstorm)

Plan: [plan/features/feature-17-the-web-gui-for-machines-on.md](../../plan/features/feature-17-the-web-gui-for-machines-on.md)

*Settled with the user (2026-11-28); ready to build.* Refined in three rounds first. The hub (Feature
16's `proccoli --web`, or later the window) reads each machine over
**SSH**: nothing listens on the network, and SSH's keys, encryption and
host checks replace the first draft's pairing codes and certificates.

```mermaid
sequenceDiagram
    participant U as User (browser)
    participant H as Hub (proccoli --web)
    participant S as ssh (one per machine shown)
    participant M as Machine B: proccoli --watch --json
    U->>H: show machine B (picked from ~/.ssh/config)
    H->>S: ssh -o BatchMode=yes B proccoli --watch --json
    S->>M: starts it (only while shown)
    M-->>H: {"time", "devices"} first, then a Readings line each update
    H-->>U: B's cards, live (SSE)
    U->>H: compare processors, last day
    H->>S: proccoli --history --json (same connection, ControlMaster)
    M-->>H: buckets on the shared time grid
    Note over H,M: the stream ends → B offline; retry 5 s … 1 min
```

**Decisions** (from the rounds and the user's answers):

| Choice | Proposed | Instead of (first draft) |
|---|---|---|
| Transport | SSH with the user's keys, `BatchMode=yes` | Each machine's API on the network |
| Trust and encryption | SSH (`known_hosts`, keys); optionally a key limited to `command="proccoli --watch --json"` | Pairing codes, pinned self-signed TLS |
| Remote cost | `proccoli --watch --json` only while shown | A listening service always on |
| Discovery | Hosts from `~/.ssh/config`, or typed | mDNS (`_proccoli._tcp` through Avahi) |
| History | Pulled per machine, `--history --json` | The same (pull first) |
| From a phone | The hub alone listens on the home network (picked interfaces, never a public one), TLS with a self-signed certificate whose fingerprint you check once, and the token | Every machine listening |
| Process names | Shown, from every machine | Hidden by default |

# Feature 16: A Web GUI, hosted locally (brainstorm)

Plan: [plan/features/feature-16-a-web-gui-hosted-locally.md](../../plan/features/feature-16-a-web-gui-hosted-locally.md)

*Settled with the user (2026-11-28); ready to build.* Refined in three rounds first. A browser view of
this machine, as a fourth client of the recorder (after the window,
`--watch` and the history): `proccoli --web`, started by systemd on the
first request and gone when nobody's looking.

```mermaid
flowchart LR
    subgraph Rec["proccoli (recorder, systemd user service)"]
        MS["MetricsService<br/>D-Bus: Devices(), Readings"]
        HS["HistoryStore (writer)"] --> DB[("history.sqlite3")]
    end
    SOCK["proccoli-web.socket<br/>127.0.0.1"] -->|"first request starts"| WEB
    subgraph WEB["proccoli --web (exits when idle)"]
        WC["WatchClient"] --> SRV["libsoup server<br/>Host + Origin checks, GET only,<br/>token cookie"]
        RO["HistoryStore (read-only)"] --> SRV
    end
    MS -->|"Readings JSON, passed on as is"| WC
    DB --> RO
    SRV -->|"/api/devices · /api/history<br/>/api/live (Server-Sent Events)"| B["Browser<br/>data/web/: HTML, JS modules, canvas<br/>(no CDN, no build step)"]
    GUI["Window: Open in Browser"] -.->|"http://127.0.0.1:PORT/#token"| B
```

**Decisions** (from the rounds and the user's answers):

| Choice | Proposed | Why |
|---|---|---|
| Where it runs | Its own process, `proccoli --web` | The recorder already serves every reading over D-Bus; a web bug can't stop recording |
| HTTP server | libsoup 3 | Measured: +2 MB on top of Gio, against +7.7 MB for `http.server` with its thread; runs on the GLib main loop; TLS and WebSockets if needed later |
| Running | systemd socket activation, exits when idle | Costs nothing until a page is opened |
| Live readings | Server-Sent Events, the recorder's JSON passed on | One-way, plain HTTP, reconnects by itself; no parsing in the server |
| Access | `127.0.0.1`, a `0600` token in the URL's `#fragment` traded for an `HttpOnly` cookie, `Host` and `Origin` checks, `GET` only | Other users and web pages can reach a local port; the fragment never reaches a server or a `Referer` |
| Processes | Shown on localhost | Only the same user can see them, as in the window; hidden by default on the network ([Feature 17](feature-17-the-web-gui-for-machines-on.md)) |
| Look | A dashboard: summary tiles with big numbers, a large chart, the busiest processes | The user's answer ("something like pihole"): read at a glance, simpler than the window |
| Scope for now | This machine, read-only | The user's answer ("only local for now"); other machines in Feature 17 |

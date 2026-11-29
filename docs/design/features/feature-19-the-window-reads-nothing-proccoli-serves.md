# Feature 19: The window reads nothing: `proccoli` serves every reading

Plan: [plan/features/feature-19-the-window-reads-nothing-proccoli-metrics.md](../../plan/features/feature-19-the-window-reads-nothing-proccoli-metrics.md)


*[PLAN.md, Feature 19](../../plan/features/feature-19-the-window-reads-nothing-proccoli-metrics.md). In three parts: **19a built** (v0.5.0: the service and
the codec), **19b built** (v0.5.0: the window on it), **19c built**
(details that need administrator rights, below).* The collector
is the only process that reads devices or writes the history; the window
shows what it sends, and reads the history read-only:

```mermaid
flowchart LR
    subgraph M["proccoli (always on: enabled for every user; D-Bus activated)"]
        DM["DeviceManager<br/>discoverers · GPU controllers"] --> HS["HistoryStore (the only writer)"]
        DM --> SVC["MetricsService (Gio D-Bus)<br/>Devices() · Subscribe() · Status() · Detail()<br/>Readings signal per update, while subscribed<br/>DeviceAdded / DeviceRemoved"]
        CODEC["snapshot_codec<br/>Snapshot ⇄ a{sv}"] --- SVC
    end
    HS --> DB[("history.sqlite3")]
    SVC -->|"session bus<br/>io.github.mamadingleberry.Proccoli.Metrics"| RDM
    subgraph W["Proccoli window (reads no devices)"]
        RDM["RemoteDeviceManager<br/>RemoteMonitor · RemoteGpuController<br/>(same interfaces as today)"] --> P["pages · sidebar · Overview · toolbar<br/>(unchanged)"]
        RH["HistoryStore, read-only<br/>backfill · export"] --> P
    end
    DB -->|"read-only"| RH
    S[("dconf")] --> M
    S --> W
```

```mermaid
sequenceDiagram
    participant W as Proccoli window
    participant B as session bus
    participant SD as systemd --user
    participant M as proccoli
    W->>B: Devices()
    alt not running
        B->>SD: activate proccoli.service
        SD->>M: start
        M->>B: owns the name
    end
    B->>M: Devices(), Subscribe()
    M-->>W: devices, properties, snapshot types
    loop each update
        M->>M: read devices, buffer history rows
        M-->>W: Readings(time, snapshots)
        W->>W: RemoteMonitor.refresh → History → updated → pages
    end
    M--xW: name lost (stopped, crashed)
    W->>W: banner "Not receiving readings", watch the name
    participant M2 as a second proccoli
    M2->>B: own the name
    B-->>M2: name lost: M owns it
    M2->>B: GetConnectionUnixProcessID(name)
    M2->>M2: log "another recorder (PID …)", write out, exit 0
```

- **One recorder per user (v0.6.0):** a recorder whose `bus_own_name` ends
  in *name lost* while it has a bus asks the bus for the owner's PID
  (`owner_pid`), logs it and calls `MetricsService.on_superseded`;
  `metrics.run` quits its loop, so `Collector.stop` commits, ends the
  session and frees the lock, and the program exits 0 (started from a
  terminal, it also names the window's program). Without a bus it keeps
  recording, as before.

- **Interfaces kept:** `RemoteDeviceManager` and its monitors have the
  `DeviceManager` / `Monitor` / `GpuController` interfaces the UI uses,
  so pages don't change; snapshots arrive as the same dataclasses.
- **What it replaces from v0.5.0:** the window's writer role, the lock
  takeover, *Record in the Background*. The collector keeps the lock
  (against a second collector).
- **Open:** the process list, Intel Details and memory module details
  ([PLAN.md, Feature 19](../../plan/features/feature-19-the-window-reads-nothing-proccoli-metrics.md), questions 1–3).
- **As built in 19a (v0.5.0):** `metrics_service.MetricsService` owns
  `BUS_NAME` (the app ID + `.Metrics`) at `OBJECT_PATH`, registers the
  interface from `INTROSPECTION`, and connects to the ticker after the
  device manager, so its `send_readings` runs after each refresh.
  Payloads are JSON strings (`Devices`, `Status`, the signals): GVariant
  has no null. A reading is `{device id: {"snapshot": …, "gpu": {state,
  message, source, sample, processes}}}`. `devices/snapshot_codec` builds
  only the classes in `TYPES`. `Subscribe` watches the caller's bus name
  (`Gio.bus_watch_name_on_connection`) so a closed window stops the
  signals. Clients call asynchronously (`watch()`).
- **As built in 19b (v0.5.0):** `devices/remote.py`: `RemoteDeviceManager`
  watches `BUS_NAME` with `AUTO_START` (the bus starts the collector
  through its D-Bus service file, `SystemdService=proccoli.service`),
  calls `Devices()`, then `Subscribe()`, and counts as connected once that
  returns. `RemoteMonitor.feed` puts each decoded snapshot on the
  window's own clock (`dataclasses.replace(time=now)`), so history
  filling and live points line up. `RemoteGpuController` keeps the GPU
  page's interface; while the source runs, a `RemoteDetailBackend` gives
  the vendor's views (`AmdgpuBackend.create_views`, NVIDIA's) the
  `sample`, `history`, `gpu` and `source_note` they read; Intel's views
  need `intel_gpu_top` itself (19c). Turning a GPU's details on or off
  is the setting only; the collector's `GpuController` follows
  `gpu-details-disabled`. Devices also carry their sort name
  (`Monitor.sort_name()`, moved there from `ui/summaries`), the
  processor's thread names and sensor, a GPU's `GpuInfo` and plan, and a
  failed device's message (its error page; *Try Again* calls `Retry`).
  `build_context(remote=True)` makes the window's devices remote (local
  only for `--demo` and tests); its `HistoryStore` is `read_only` (no
  lock, never writes, never takes over). The process list stays in the
  window. The window shows a banner over every page when readings stop
  (after a 5 s grace at start), with *Try Again* (`reconnect`).
  Packaging: the D-Bus service file, a `user-preset` (`enable`), and the
  metrics package's `postinst` enables the unit for every user
  (`systemctl --global enable`) and restarts it for those logged in.

## Details that need administrator rights (19c)

The recorder can't show a password prompt, and the window reads no
devices. So the window **asks and starts**, and the recorder **reads and
records**: the window runs the source through `pkexec` and the helper,
and sends the read end of its output over D-Bus as a Unix file
descriptor.

```mermaid
sequenceDiagram
    participant U as User
    participant W as Window (RemoteGpuController)
    participant P as pkexec → proccoli-helper gpu-top → intel_gpu_top
    participant R as Recorder (MetricsService → GpuController)
    R-->>W: Readings: detail_state NEEDS_AUTH
    U->>W: Authenticate (GPU page, or at start-up)
    W->>P: System.spawn_reading(["pkexec", helper, "gpu-top", interval, card])
    P-->>U: the system's password prompt
    W->>R: AttachDetail(gpu id, fd) — the pipe's read end
    R->>R: attach_detail(fd) → IntelGpuTopBackend.start_stream(fd) → StreamReader.start_fd
    P-->>R: JSON samples, while it's read
    R->>R: record each sample; RUNNING
    R-->>W: Readings with the latest sample → RemoteIntelDetail (Intel's own history) → Details tabs
    Note over P,R: the recorder stops reading (exit, details off) → the helper stops intel_gpu_top
```

**Decision** (question 2, chosen when 19c was built; open to change):

| Option | For | Against |
|---|---|---|
| Drop Intel Details | Nothing to build | Intel users lose a whole page |
| The window runs `intel_gpu_top` itself, not recorded | Simple | The window reads a device; nothing in the history |
| An installed rule grants the recorder the rights | No prompt | A standing privilege for a background service |
| **The window asks and starts it, the recorder reads it (fd over D-Bus)** | The window reads nothing; readings recorded, and they outlive the window | A new interval or a recorder restart needs another *Authenticate* |

Memory module details (question 3) stay in the window through the
helper: a property read once on request, not a reading.

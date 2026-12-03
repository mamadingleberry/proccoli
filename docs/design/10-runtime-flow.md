# 10. Runtime flow

Two programs run: the recorder (`proccoli`) reads the devices and keeps
the history; the window (`proccoli-gui`) shows them, and so can
`proccoli --watch` in a terminal (§10.4). See
[DESIGN_UML.md](DESIGN_UML.md) for the deployment picture.

## 10.1 The recorder starts

```mermaid
sequenceDiagram
    participant SD as systemd (user)
    participant R as metrics.main / run
    participant C as build_metrics_context
    participant DM as DeviceManager
    participant GC as GpuController
    participant HS as HistoryStore (writer)
    participant MS as MetricsService
    SD->>R: start proccoli.service (at log-in, or at boot when lingering)
    R->>R: Runtime.start(): log file, stall watchdog, exception hook
    R->>C: build_metrics_context(settings)
    C-->>R: MetricsContext (System, SysRoot, DeviceManager, Ticker)
    R->>DM: devices.start(ticker): discover CPU, memory, GPUs, drives, network, batteries
    DM->>GC: a GpuController per GPU: best SUMMARY source, DETAIL source unless it needs a password
    R->>HS: open history.sqlite3, take the HistoryLock (one writer)
    R->>MS: own APP_ID.Metrics on the session bus
    Note over MS: another recorder already owns it: leave (one per user)
    R->>R: watch the system bus for the machine recorder: when it serves, leave (status 3)
```

The machine recorder ([Feature 25](features/feature-25-a-recorder-for-the-whole-machine.md))
starts the same way from `proccoli-system.service` at boot, with
`--system`: its settings from `/etc/proccoli/recorder.conf`, its history
in `/var/lib/proccoli` (group-readable), its name on the system bus, and
its signals to subscribers only. A window at start follows it when it
serves and its history is readable.

## 10.2 The window starts

```mermaid
sequenceDiagram
    participant A as Application
    participant C as build_context(remote=True)
    participant RDM as RemoteDeviceManager
    participant MS as MetricsService (recorder)
    participant HS as HistoryStore (read-only)
    participant W as MainWindow
    A->>A: Runtime.start(); Settings; the profile (Lightweight Mode or not)
    A->>C: build_context(settings, remote=True)
    C-->>A: AppContext (RemoteDeviceManager, ProcessMonitor, ProcessActions, helper)
    RDM->>MS: its RecorderClient watches the bus name (starts the recorder if it's away), Describe()
    MS-->>RDM: the devices message → a RemoteMonitor each (an older recorder: Devices())
    RDM->>MS: Listen() (an older recorder: Subscribe()); the recorder commits its buffer first
    MS-->>RDM: Message: readings → snapshots again (from_protocol) → each monitor's refresh
    A->>HS: open the history read-only
    A->>W: create the window
    RDM-->>W: device-added × N → a page each (ctx.pages), sidebar groups, the Overview
    HS-->>W: each device's graphs filled from the history (one per idle call)
```

## 10.3 Each update

```mermaid
sequenceDiagram
    participant T as Ticker (recorder)
    participant M as Monitors
    participant HS as HistoryStore (writer)
    participant MS as MetricsService
    participant RM as RemoteMonitor (window)
    participant P as visible page
    participant SB as StackSidebar
    T->>M: refresh(now): sample() → Snapshot, history.add()
    M-->>HS: updated → buffered, committed every 10 s (one transaction)
    T->>MS: send_readings() (only while someone subscribes)
    MS-->>RM: Message (a readings message), through RecorderClient and RemoteDeviceManager
    RM->>RM: feed_message(): the snapshot again (from_protocol), history.add() on the window's clock
    RM-->>P: updated (only a mapped page redraws)
    RM-->>SB: updated → the entry's summary and meter
```

- **Processes** are read by the window itself (`ProcessMonitor`): too
  many and too fast-changing to send. It scans only while Apps,
  Processes or the Overview's busiest tables are on screen; Apps and
  Processes also stop while the window is suspended (screen locked,
  minimised). Each table refresh is one splice.
- **A time range change:** the window asks the recorder to `Flush()`,
  then refills its graphs from the history at the new step.
- **Hidden pages** keep their history but don't redraw; a page drawn again
  shows its full history at once.
- **The recorder goes away:** the window shows a banner with *Try Again*,
  and picks the readings up when the recorder is back.

## 10.4 `proccoli --watch`

A third client of the recorder, in the terminal
([Feature 40](features/feature-40-a-terminal-watch-view.md)). One
`GLib.MainLoop` drives it all.

```mermaid
sequenceDiagram
    participant U as the user
    participant A as WatchApp
    participant WC as WatchClient
    participant MS as MetricsService
    participant PM as ProcessMonitor
    participant LF as LogFollower
    participant JF as JournalFollower
    participant T as Terminal (curses)
    U->>A: proccoli --watch (a terminal at both ends; else a line per update)
    A->>WC: watch APP_ID.Metrics
    WC->>MS: Describe(), Listen() (when the name appears; an older recorder: Devices(), Subscribe())
    A->>LF: open each log at its end
    A->>JF: journalctl --follow (systemd's lines about proccoli.service, the last 10 first)
    loop each update
        MS-->>WC: Message (a readings message) → WatchState (drawn only on the Overview)
    end
    loop every second
        A->>LF: poll() → new lines into the bounded deque (drawn only on Logs)
    end
    JF-->>A: each new entry → the same deque, tagged systemd
    U->>A: a key (Tab, 1-3, arrows, s, /, f, q)
    A->>PM: refresh() at the Update Interval, only while Processes shows
    A->>T: render(state, width, height) → draw
```

- **No recorder:** the Overview says so and how to start it; the name is
  watched, so a recorder that starts later fills it in.
- **A resize** (SIGWINCH) redraws at the new size.

## 10.5 `proccoli --web`

The browser's client of the recorder
([Feature 16](features/feature-16-a-web-gui-hosted-locally.md)). One
`GLib.MainLoop` drives it: libsoup's server, the `WatchClient` and a
housekeeping timer.

```mermaid
sequenceDiagram
    participant U as the user
    participant W as the window (Open in Browser)
    participant S as proccoli-web.socket
    participant WS as WebServer (proccoli --web)
    participant MS as MetricsService
    participant B as the browser
    U->>W: main menu → Open in Browser
    W->>S: systemctl --user start proccoli-web.socket
    W->>W: read (or create) web-token → http://127.0.0.1:8737/#code
    W->>B: open the address
    B->>S: GET / (the first request starts proccoli --web with the socket)
    WS->>MS: Describe(), Listen() (WatchClient, the messages' text)
    B->>WS: GET /api/session, X-Proccoli-Token: code
    WS->>WS: a new web-token (this code is used up), a random cookie kept in memory for 12 h
    WS-->>B: 204, Set-Cookie (HttpOnly, SameSite=Strict, Max-Age)
    B->>WS: /api/devices, /api/history?range=1h, /api/live
    loop each update
        MS-->>WS: Message (a readings message) → an SSE readings event to each open page, unread
    end
    loop every 2 s, while the tab shows
        B->>WS: /api/processes (ProcessMonitor held while asked for)
    end
    Note over WS: 5 min with no request let in and no open stream → leaves (its cookies with it); the socket waits again
```

- **Help** (F1, [Feature 75](features/feature-75-the-user-guide-from-the-app.md)):
  the same start, then `http://127.0.0.1:8737/guide/` without the code;
  the guide's pages are made from the installed Markdown when asked for,
  and need no cookie.
- **No recorder:** `/api/devices` says `running: false` and the page
  says how to start it; the history and processes still show.
- **No sign-in code** (a bookmark, another user): every `/api/` path
  answers 401 and the page shows *Locked* with how to get the address.
- **Run by hand** (`proccoli --web`): it listens itself, prints the
  address and stays until Ctrl+C.

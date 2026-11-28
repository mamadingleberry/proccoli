# Feature 40: `proccoli --watch`, a terminal view in three tabs

Plan: [plan/features/feature-40-a-terminal-watch-view.md](../../plan/features/feature-40-a-terminal-watch-view.md)

*✅ Built; in v0.8.0.*

`proccoli --watch` today prints one line per update the recorder sends.
This feature turns it into a full-screen terminal view with three tabs:

- **Overview:** each device as the full sidebar shows it (Graphs and
  Details): its name, a bar for its percentage, and its detail
  lines (usage text, detail text). Devices without a percentage (a
  network connection) get their two speeds and no bar, as in the sidebar.
- **Processes:** the Processes page's table, read-only: name, CPU,
  memory, GPU where known, PID, user (in that order, so a narrow
  terminal drops the least needed first). The GPU column shows only
  when the recorder's readings carry per-process GPU use (each GPU's
  `processes` in `Readings`): `--watch` starts no GPU backends of its own. It can be sorted by any column and
  filtered by name; nothing else (no ending, killing, opening or info
  dialogs).
- **Logs:** the recorder's and the window's logs, followed live from the
  moment `--watch` starts. Only the last `--log-lines N` lines are kept
  in memory (default 1000).

It runs where the recorder runs: in the `proccoli` package, without Gtk,
so it works over SSH and on a machine without a screen. When standard
output isn't a terminal (a pipe, a file), or with `--plain`, it keeps
today's line-per-update output.

## Shape

```mermaid
flowchart LR
    subgraph Watch["proccoli --watch (package proccoli, no Gtk)"]
        Client["WatchClient<br/>Devices(), Subscribe(), Readings"] --> State["WatchState<br/>devices · readings · processes · log lines (bounded)"]
        PM["ProcessMonitor<br/>(SysRoot)"] --> State
        Logs["LogFollower<br/>proccoli.log · proccoli-gui.log"] --> State
        State --> Render["watch/render.py<br/>pure: state + size → lines"]
        Render --> Term["Terminal<br/>(curses, injected)"]
        Keys["keys: Tab · 1-3 · arrows · s · / · q"] --> State
    end
    Svc["MetricsService<br/>(the recorder)"] -- "Readings" --> Client
    Files[("$XDG_STATE_HOME/proccoli/*.log")] --> Logs
    Proc[("/proc")] --> PM
```

- **`WatchState`** (display-free): the devices and their latest readings,
  the process rows with the sort column and filter, the log lines in a
  `collections.deque(maxlen=log_lines)`, the tab shown and the scroll
  position. Key presses become method calls on it.
- **`watch/render.py`** (pure): `render(state, width, height) -> list of
  (text, style)` lines per tab; bars, column widths and truncation are
  arithmetic, so they're tested without a terminal.
- **`Terminal`**: the thin curses shell, injected (a `FakeTerminal` in
  tests). It draws what `render` returns, reads keys, and reports resizes.
- **`WatchClient`**: today's `watch()` D-Bus code, split out: `Devices()`,
  `Subscribe()`, the `Readings`, `DeviceAdded` and `DeviceRemoved`
  signals; it watches the bus name, so a recorder that starts or restarts
  later is picked up.
- **`LogFollower`**: opens each log at its end when `--watch` starts,
  reads what's appended, and reopens after the log rotates (a new inode
  rather than a smaller size, since that's how `RotatingFileHandler`
  rotates). It keeps the old file open, so the lines written just before
  the rotation aren't lost. A one-second poll, not `Gio.FileMonitor`:
  the logs change rarely, and a poll works the same on every file
  system. File access goes through an injected opener.
- **`WatchApp`** (`watch/terminal.py`) ties them up: one `GLib.MainLoop`
  drives D-Bus signals, the keyboard (`GLib.unix_fd_add_full` on standard
  input), `SIGWINCH`, the process timer and the log poll. Timers, the
  terminal, the client, the monitor and the follower are injected.
- **The plain output** (`print_updates`, `--plain` or a pipe) sits on
  `WatchClient` too, so it also waits for a recorder that isn't running
  yet and prints `added:` / `removed:` lines for devices.
- While the screen is up, logging to the terminal is off (it would break
  the screen); the log files, which the Logs tab shows, still get it.

## Behaviour

- **No work for what isn't on screen:** the process table is read only
  while the Processes tab is shown (at the Update Interval); readings
  update state on every tab but draw only for the Overview; log lines
  are always kept (they'd be lost otherwise) but drawn only on Logs.
- **The recorder isn't running:** the Overview says so and how to start
  it (`systemctl --user start proccoli`); Processes and Logs still work.
- **Keys:** Tab / Shift+Tab and 1–3 switch tabs; arrows, Page Up/Down,
  Home/End scroll; `s` / `S` change the sort column and direction; `/`
  filters by name and Escape clears it; `f` on Logs pauses or resumes
  following; `q` or Ctrl+C quits. A help line at the bottom lists them.
- **No colors:** styles are plain attributes (bold, reverse for the tab
  shown, underline for headers, dim), the same on every terminal and the
  Linux console. A bar is a thin line (`━`) from 0 to the reading on a
  blank background between two end marks (`│━━━━      │  37 %`), and is
  left out when it would be shorter than four cells. Nothing is told by
  style alone (bars carry their percentage, log lines their
  name).
- **Resize:** the screen is redrawn at the new size; columns that don't
  fit are dropped from the right, and names are cut with "…".

## Memory, for a small computer

`--watch` is meant to run on a computer with little memory too (a
Raspberry Pi). Measured with this machine's recorder, in a pty: about
28 MB resident on the Overview and 29 MB with the Processes tab open,
of which about 20 MB is Python with PyGObject and Gio, the floor for
anything that talks D-Bus here. To stay near that floor:

- **No device classes:** `WatchClient` reads the three fields it shows
  (`usage`, `usage_text`, `detail_text`) straight from each snapshot's
  JSON into a `Reading` tuple, and each process's GPU use straight from
  the GPU's `processes`. `snapshot_codec` would load every device and
  GPU module (about 5 MB). The bus names live in `metrics_bus.py`, so
  neither `--watch` nor the window loads `metrics_service` to find the
  recorder. `tests/test_watch.py` checks that no device, GPU, service
  or history module is loaded.
- **`--watch` is dispatched first** in `metrics.main()`, before the
  recorder's own imports (the history store, SQLite).
- **Nothing kept that isn't shown:** leaving the Processes tab stops the
  table and lets go of it (`ProcessMonitor.release()` under the
  recorder's profile, and the rows in `WatchState`); log lines are drawn
  from the deque with `islice`, not copied whole each frame.
- **Log lines:** 1000 by default, about 150 KB of text.

## Decisions

### Where it's drawn

**Context:** `--watch` belongs to the recorder's package, which never
imports Gtk and runs on machines without a screen. Proccoli takes
nothing from pip.

| Option | How | For | Against |
|---|---|---|---|
| curses | Python's own `curses` module | In every Python; works over SSH and on a headless machine; no new package | Plain widgets; drawing and layout are written by hand |
| Textual or urwid | A terminal UI library | Ready-made tabs, tables and scrolling | A package outside the defaults; breaks "system packages only" |
| A small GTK window | Another window in `proccoli-gui` | Reuses the widgets | Needs a display; doesn't help over SSH or on a headless Pi |

**Decision:** curses (settled with the user). **Trade-offs:** the tab bar,
table and scrolling are Proccoli's own code; keeping the layout in the
pure `render` module keeps that code tested.

### Where the process list comes from

**Context:** the recorder serves device readings over D-Bus but not
processes: the window reads `/proc` itself, because the tables change
too fast and are too large to send.

| Option | How | For | Against |
|---|---|---|---|
| `--watch` reads `/proc` | `ProcessMonitor` through `SysRoot`, as the window does | No new D-Bus API; the recorder does no extra work | The process code runs in a second process while `--watch` is open |
| The recorder serves it | A new `Processes` call or signal | One reader for everything | More on the bus, and work in the recorder that only `--watch` needs |

**Decision:** `--watch` reads `/proc` itself (settled with the user).
`processes/` is already in the `proccoli` package, so nothing moves.

### Which logs the Logs tab follows

**Context:** the recorder and the window each keep a log under
`$XDG_STATE_HOME/proccoli/`, capped in size. The recorder runs as a
systemd user service, so its standard error also reaches the journal on
systemd systems. Asked whether `journalctl` is on ARM and other
distributions: it is wherever systemd is (Debian, Ubuntu, Raspberry Pi
OS, Fedora, Arch), and absent without it (Alpine, Devuan, Void). On
Raspberry Pi OS the journal is often kept in memory only, where
`journalctl --user` may show nothing and the system journal needs the
`adm` or `systemd-journal` group.

| Option | How | For | Against |
|---|---|---|---|
| Proccoli's log files | Follow `proccoli.log` and `proccoli-gui.log`, each line tagged with its program | Works on every system; no subprocess; already capped | Misses what happens before logging starts (an import error) |
| The journal | `journalctl --user -u proccoli -f` as a subprocess through `System` | Catches crashes before logging starts | Needs systemd and `journalctl`; may be empty on a volatile journal; misses the window's log |
| Both | Files, plus the journal where `journalctl` answers | The most complete | Duplicate lines to merge; two code paths |

**Decision:** both, without the duplicates (settled with the user after
seeing a sample of each): the log files, plus **only systemd's own lines**
about `proccoli.service` from the journal (started, stopped, failed, its
CPU time and memory peak). The recorder's own output also reaches the
journal, but it's already in its log file, so it's filtered out
(`SYSLOG_IDENTIFIER=systemd`). `watch/journal.py`'s `JournalFollower`
runs `journalctl --user --unit=proccoli.service SYSLOG_IDENTIFIER=systemd
--follow --output=json --lines=10` through `System.stream_reader()`, and
each entry becomes a line like the log files' (UTC time, a level from its
syslog priority, the message), tagged `systemd`. The last 10 show at
start, since the stop that made you look has usually already happened.
Without `journalctl` there are none, and the tab's header says so.
`journalctl` costs about 1 MB of its own memory. It also maps about
40 MB of journal files, but that's page cache the system can take back.

### How many log lines are kept

**Decision:** `--log-lines N`, default 1000, between 10 and 100 000; no
saved setting (settled with the user). At about 150 bytes a line, the
default holds roughly 150 KB.

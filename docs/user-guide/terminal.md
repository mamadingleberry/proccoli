# In a terminal, and the command line

[User guide](../USER-GUIDE.md) › In a terminal

## proccoli --watch

`proccoli --watch` shows Proccoli in the terminal, over SSH too and on a
computer without a screen. It comes with the recorder, so it works where
only `proccoli` is installed. It uses no colors, so it looks the same in
any terminal, light or dark, and it's light enough for a small computer
such as a Raspberry Pi: about 30 MB of memory. It has three tabs:

- **Overview:** each device with its readings, as the sidebar shows
  them, and a bar: a thin line from 0 to the reading between two marks
  (`│━━━━━━        │  37 %`). A network connection has its two speeds
  and no bar. If the recorder isn't running, it says so and how to start
  it (`systemctl --user start proccoli`), and fills in as soon as it
  starts.

  | Light terminal | Dark terminal |
  |---|---|
  | ![--watch, Overview (light)](../screenshots/watch-overview-light.png) | ![--watch, Overview (dark)](../screenshots/watch-overview-dark.png) |

- **Processes:** every process with its processor and memory use, PID
  and user (and GPU use, where the recorder reads it). You can sort it
  and filter it by name; to end a process, use the window. It reads the
  processes only while this tab is showing.

  | Light terminal | Dark terminal |
  |---|---|
  | ![--watch, Processes (light)](../screenshots/watch-processes-light.png) | ![--watch, Processes (dark)](../screenshots/watch-processes-dark.png) |

- **Logs:** what the recorder and the window log
  (`~/.local/state/proccoli/proccoli.log` and `proccoli-gui.log`), from
  the moment `--watch` started. Each line says which program wrote it.
  On systems with systemd, it also shows systemd's own lines about the
  recorder, starting with its last 10: when it started, stopped or
  failed, and how much memory it used. These explain a recorder that
  went missing. Only the last 1000 lines are kept; `--log-lines N` keeps
  another number (10 to 100 000).

  | Light terminal | Dark terminal |
  |---|---|
  | ![--watch, Logs (light)](../screenshots/watch-logs-light.png) | ![--watch, Logs (dark)](../screenshots/watch-logs-dark.png) |

| Keys | Action |
|---|---|
| Tab / Shift+Tab, or 1, 2, 3 | Next or previous tab, or a tab by number |
| ↑ ↓, Page Up / Page Down, Home / End | Scroll |
| s / S | Processes: sort by the next column / reverse the order |
| / then Enter | Processes: filter by name (Esc clears it) |
| f | Logs: pause or follow new lines (scrolling up pauses; End follows) |
| q or Ctrl+C | Quit |

When the output goes to a pipe or a file, or with `--plain`, it prints a
line per update instead, the way older versions did.

## Command line

Both programs list their options with `--help`, and have a man page
(`man proccoli`, `man proccoli-gui`).

**`proccoli`**, the recorder. Without options it records in the
foreground until stopped (usually systemd runs it for you):

| Option | What it does |
|---|---|
| `--watch` | The readings, processes and logs in the terminal (above) |
| `--plain` | With `--watch`: a line per update instead |
| `--log-lines N` | With `--watch`: keep the last N log lines (1000 by default) |
| `--status` | Who's recording, since when, and how big the history is (with `--system`, the whole machine's history) |
| `--once` | Read every device once, print it, and write nothing: a quick check that Proccoli can read your hardware |
| `--start-at-boot` | Record from boot, not only while you're logged in |
| `--no-start-at-boot` | Record only while you're logged in (the default) |
| `--system` | Record for the whole machine; the system service runs this ([Recording for the whole machine](files-and-privacy.md#recording-for-the-whole-machine)) |
| `--debug` | Write debugging detail to the terminal |
| `--version` | Its version |

**`proccoli-gui`**, the window:

| Option | What it does |
|---|---|
| `--demo` | A made-up computer instead of your own: every page, with invented devices and activity |
| `--lightweight` | Lightweight Mode for this run ([Lightweight Mode](lightweight-mode.md)) |
| `--debug` | Write debugging detail to the terminal |
| `--version` | Its version |

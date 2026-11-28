# Feature 40: `proccoli --watch`, a terminal view in three tabs

Design note: [design/features/feature-40-a-terminal-watch-view.md](../../design/features/feature-40-a-terminal-watch-view.md)

*✅ Built; in v0.8.0.*

**Asked:** "`proccoli --watch` to have three tabs: Overview (which will
include progress bars and basic stats, essentially what the Full Sidebar
View with Graphs and Details displays), Processes (basically the same as
the Processes pane but without the vast majority of clickable
functionality), and Logs which will show running live logs starting from
when the `--watch` process started and keeping only a configurable -
with default - number of log lines in memory."

**Settled with the user (2026-11-28):**
- A terminal view drawn with curses; the old line-per-update output stays
  for pipes and with `--plain`.
- The Processes tab reads `/proc` itself, as the window does; it can sort
  and filter by name, nothing more.
- `--log-lines N`, default 1000.
- Logs: they asked whether `journalctl` is on ARM and other
  distributions (answered in the design note). After a sample of each:
  "yes include those systemd logs": the log files, plus systemd's own
  lines about the recorder's service.

**Steps:**

| Step | Create / change | Test |
|---|---|---|
| F40.1 | `watch/client.py`: today's `watch()` D-Bus code as `WatchClient` (devices, readings, added/removed, the bus name watched so a later recorder is picked up); `--watch --plain` and a non-terminal standard output keep the line output on top of it | The existing watch tests, moved; `test_a_recorder_started_later_is_picked_up`; `test_plain_output_when_not_a_terminal` |
| F40.2 | `watch/state.py`: `WatchState` (devices, readings, process rows, sort, filter, tab, scroll, log lines in a bounded deque) | `test_log_lines_are_capped`, `test_sort_and_filter_processes`, `test_tab_keys_switch_tabs`, `test_scrolling_stops_at_the_ends` |
| F40.3 | `watch/logs.py`: `LogFollower` (from the end at start, appended lines, reopen on rotation, each line tagged with its program; an injected opener) | `test_only_lines_after_start_are_shown`, `test_a_rotated_log_is_followed`, `test_a_missing_log_is_waited_for` |
| F40.4 | `watch/render.py`: the Overview (name, text bar, detail lines; no bar without a percentage; the bar's look *superseded by F40.7*), the Processes table and Logs, for any width and height | `test_overview_bar_widths`, `test_a_network_device_has_no_bar`, `test_columns_drop_on_a_narrow_terminal`, `test_names_are_cut_with_an_ellipsis`, `test_not_running_says_how_to_start_it` |
| F40.5 | `watch/terminal.py`: the curses `Terminal` (draw, keys, resize, colors off with `NO_COLOR`; *superseded by F40.7*) and the main loop; `--log-lines`; the process ticker runs only on the Processes tab | `FakeTerminal` drives a whole session: `test_processes_are_read_only_on_their_tab`, `test_resize_redraws`, `test_no_color_means_no_color` (*superseded by F40.7*); a pty smoke test starts `proccoli --watch` against a private bus and quits with `q` |
| F40.6 | Docs: the user guide's `--watch` section and keys; `DESIGN_UML.md`'s deployment diagram (a third client of the recorder); §3, §4 and §10 | `tests/test_docs.py` |
| F40.7 | No colors: styles are plain attributes; the bar a thin line from 0 to the reading on a blank background between end marks (supersedes the colors in F40.5 and the block bar in F40.4) | `test_no_colors_only_plain_attributes`, `test_fit_and_bar`, `test_overview_bar_widths` |
| F40.8 | Lighter for a small computer: `Reading` read from the JSON (no device classes), `metrics_bus.py` for the bus names, `--watch` dispatched before the recorder's imports, process rows dropped off their tab, logs drawn with `islice` | `test_watch_loads_no_device_modules`, `test_a_reading_is_read_straight_from_the_json`, `test_processes_are_read_only_on_their_tab` |

| F40.9 | `watch/journal.py`: `JournalFollower` (systemd's lines about `proccoli.service`: the last 10, then new ones, through `System.stream_reader()`), `journal_line`; the Logs header says when there's no `journalctl` | `JournalTest` (`test_an_entry_reads_like_a_log_file_line`, `test_followed_through_the_system_s_stream_reader`, `test_no_journalctl_no_lines_and_the_tab_says_so`), `test_systemd_s_lines_join_the_logs` |

**Found while doing it:**
- The recorder's `Readings` already carry each GPU's per-process use, so
  the Processes tab's GPU column comes from there; `--watch` starts no
  GPU backends of its own. The column shows only when a GPU reports it.
- Columns are ordered Name, CPU, Memory, GPU, PID, User, so a narrow
  terminal drops the PID and user first.
- The Overview scrolls by screen lines, not by device (each device is
  three lines).
- Logs are polled once a second rather than watched with
  `Gio.FileMonitor`: they change rarely, and a poll works on every file
  system. The old file is kept open across a rotation, so its last lines
  aren't lost.
- The old `metrics_service.watch()` became `watch.client.print_updates`;
  it now waits for a recorder that isn't running (it used to quit) and
  prints devices added and removed.
- Logging to the terminal is turned off while the screen is up.

- Asked afterwards (2026-11-28): "even simpler (no colors, consider a
  device with very little memory - consider maybe a 2-pixel wide
  whitebar or something that extends from min to max on a blank
  background)". Built as F40.7 and F40.8. Memory went from 30.3 MB to
  28.0 MB resident on the Overview (15.0 to 13.6 MB anonymous); most
  of what's left is Python with PyGObject and Gio.

**Cost (first stage):** 10.4 min; 49 model calls; 55,512 output tokens, 197,754 new input tokens, 5,755,203 cached input tokens re-read; ~$3.69 at API prices
**Cost (second stage, F40.7–F40.8):** 5 min; 17 model calls; 17,251 output tokens, 24,292 new input tokens, 3,107,508 cached input tokens re-read; ~$1.16 at API prices. Both stages: 15.4 min, ~$4.85.
**Cost (third stage, F40.9, systemd's lines):** 3 min; 23 model calls; 14,586 output tokens, 29,828 new input tokens, 3,866,301 cached input tokens re-read; ~$1.30 at API prices. All three stages: 18.4 min, ~$6.15.

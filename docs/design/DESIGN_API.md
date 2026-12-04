# Interfaces (API)

Every interface that other programs or people can script against, with
what each one promises. Some of this is also written in other places:
each program's `--help` and its man page (`data/man/proccoli.1`,
`data/man/proccoli-gui.1`, generated from the argparse options by
`packaging/make-man.py`), the user guide's
[In a terminal](../user-guide/terminal.md) and
[Files, privacy and recording for the whole machine](../user-guide/files-and-privacy.md),
and this file. **A change to one of these interfaces updates all of them
in the same change.**

```mermaid
flowchart LR
    U(["person / script"]) -->|"CLI"| R["proccoli<br/>(recorder)"]
    U -->|"CLI"| G["proccoli-gui<br/>(window)"]
    G -->|"D-Bus …Metrics"| R
    W["proccoli --watch"] -->|"D-Bus …Metrics"| R
    B(["browser"]) -->|"HTTP 127.0.0.1:8737"| WEB["proccoli --web"]
    WEB -->|"D-Bus …Metrics"| R
    G -->|"pkexec"| H["proccoli-helper<br/>(root)"]
    A(["administrator"]) -->|"recorder.conf"| R
    R --> DB[("history.sqlite3")]
    G -->|"Export Statistics"| X["CSV + export.json<br/>(+ database copy)"]
    DB --> X
```

## Versions and breaking changes

What is versioned:

| What | Where | Meaning |
|---|---|---|
| The package version | `src/proccoli/__init__.py` `__version__` (semantic versioning); between releases the next one's `X.Y.Z-dev`, which a package build spells `X.Y.Z~dev.<time>.<commit>` (`packaging/deb_version.py`) so the release replaces it, and whose *About* shows the newest release's notes | Every interface below; printed by `--version`, in D-Bus `Status`, in `export.json` |
| The history database schema | `meta.schema` row, `SCHEMA_VERSION` in `core/history_db.py` (now `2`) | [DESIGN_DB.md](DESIGN_DB.md): older files gain tables, a newer one stops a writer |
| The privileged helper's protocol | `PROTOCOL = 4` in `helper/proccoli_helper.py` | Read from the installed file before any call (below) |
| The readings protocol | `"protocol": [1, 2]` in every message; `VERSION` in `protocol/__init__.py` | [PROTOCOL.md](PROTOCOL.md): readers take their own major version and ignore unknown fields ([Feature 43](features/feature-43-a-versioned-readings-protocol.md)) |
| The window's D-Bus readings | none: class-tagged JSON | Internal: kept one release beside the protocol, for a window older than it |

A **breaking change** is one that makes a working script, client or file
reader fail or misread; it needs a major version (after 1.0.0), a line in
the release notes, and the places above updated together. Adding an
option, a method, a JSON key or a CSV file is not breaking; readers must
ignore what they don't know. Each section lists what counts as breaking
for that interface.

## 1. `proccoli` (the recorder) command line

`proccoli [OPTIONS]`, from `build_parser()` in `src/proccoli/metrics.py`.
At most one of the first group (mutually exclusive); with none, it
records in the foreground until SIGTERM or SIGINT. How it starts and
records: [§10 Runtime flow](10-runtime-flow.md),
[Feature 13](features/feature-13-record-the-history-in-the-background.md).

| Option | Group | Does | Output | Exit |
|---|---|---|---|---|
| (none) | | Records: writes the history, serves D-Bus on the session bus | Log on stderr and in `~/.local/state/proccoli/proccoli.log` | 0 on a signal; 3 when another recorder already serves the readings |
| `--once` | action | Two samples an update interval apart, prints them, writes nothing | `<id> (<name>)` then `  <reading>: <value> <unit>` lines, sorted | 0 |
| `--status` | action | Who holds `history.lock`, since when, size, oldest run, runs in the last day; with `--system`, the machine's history ([Bug 38](bugs/bug-38-proccoli-system-status-reads-your-own-history.md)), or a line saying only root and the `proccoli` group can read it | `History:`, `Recording:` / `Not recording:`, `Size on disk:`, `Oldest recording:`, `Runs in the last day:` lines | 0 recording, 1 not |
| `--watch` | action | The live view in the terminal, from the running recorder over D-Bus ([Feature 40](features/feature-40-a-terminal-watch-view.md), [§10](10-runtime-flow.md)) | Full screen; `q` quits | 0 |
| `--web` | action | The browser view: serves the page and its readings on `127.0.0.1` (§7); from its socket unit it leaves after 5 min idle ([Feature 16](features/feature-16-a-web-gui-hosted-locally.md)) | Run by hand: `Open http://127.0.0.1:PORT/#TOKEN (Ctrl+C stops)` | 0 on Ctrl+C or idle; 1 without libsoup 3 or when the port is taken |
| `--url` | action | Starts the browser view's socket (`systemctl --user start proccoli-web.socket`; the default port only), then prints its address with its sign-in code; creates the code on first use. When it can't start it (no `systemctl`, the start fails, another `--port`), it still prints the address and says on stderr why and to run `--web` | `http://127.0.0.1:PORT/#TOKEN` | 0; 1 when the view wasn't started |
| `--start-at-boot` | action | Turns on lingering (`loginctl`) | One line saying what it did | 0, or 1 when it couldn't ([Feature 22](features/feature-22-recording-from-boot.md)) |
| `--no-start-at-boot` | action | Turns lingering off | One line | 0 or 1 |
| `--system` | | The machine recorder: settings from `recorder.conf` (§6), history `$STATE_DIRECTORY` or `/var/lib/proccoli`, D-Bus on the system bus ([Feature 25](features/feature-25-a-recorder-for-the-whole-machine.md)) | Log in the state directory | as (none) |
| `--plain` | | With `--watch`: one line per update; also chosen when stdin or stdout isn't a terminal | `N devices: …`, then `<ISO UTC>  <name> <reading> · …`, `added: <id>`, … | 0 (Ctrl+C) |
| `--port N` | | With `--web` or `--url`: the port, 1024–65535, default 8737 | | 2 when out of range |
| `--log-lines N` | | With `--watch`: log lines kept, default 1000, 10–100000 | | 2 when out of range |
| `--debug` | | Debug logging on stderr | | |
| `--version`, `-h` / `--help` | | | `proccoli X.Y.Z`, the usage | 0 |

| Exit status | Meaning |
|---|---|
| 0 | Success, or stopped by SIGTERM / SIGINT |
| 1 | `--status`: nothing is recording; `--start-at-boot` / `--no-start-at-boot` failed |
| 2 | Bad options (argparse) |
| 3 | `EXIT_SUPERSEDED`: another recorder (or the machine recorder) serves the readings; the units' `SuccessExitStatus=3` and `RestartPreventExitStatus=3` rely on it |

**Breaking:** removing or renaming an option or changing what it does;
changing an exit status's meaning (3 above all, which the systemd units
read); changing the `--status` line labels, the `--once` line shape or
the `--plain` line shape (scripts parse them); moving the files listed in
the man page.

## 2. `proccoli-gui` (the window) command line

`proccoli-gui [OPTIONS]`, from `build_parser()` in `src/proccoli/app.py`.
It reads only from a recorder, starting one when none is running
([Feature 48](features/feature-48-the-window-reads-only-from-a-recorder.md),
[§9.2 Window behaviour](09.2-window-behaviour.md)).

| Option | Does |
|---|---|
| `--demo` | A made-up computer: synthetic devices, nothing real read ([Feature 66](features/feature-66-demo-mode-shows-every-page.md)) |
| `--lightweight` | Lightweight Mode for this run ([Feature 1](features/feature-01-lightweight-mode.md)); dropped from the arguments when the window restarts itself |
| `--debug` | Debug logging on stderr (otherwise warnings only) |
| `--version`, `-h` / `--help` | `proccoli-gui X.Y.Z`, the usage |

Exit status: the GApplication's (0 normally), 2 for bad options. Other
arguments aren't passed to GApplication (only the program name is).
It's a single-instance application (`io.github.mamadingleberry.Proccoli`):
a second start brings the open window forward, on its Overview.

**Breaking:** removing or renaming an option; changing the application
ID (desktop file, D-Bus names and settings schema all use it).

## 3. D-Bus: `io.github.mamadingleberry.Proccoli.Metrics`

Served by the recorder (`src/proccoli/metrics_service.py`; names in
`metrics_bus.py`). Read in the [protocol](PROTOCOL.md) by the window (`devices/remote.py`)
and by `--watch` and the browser view (`watch/client.py`), each through
the shared `RecorderClient` (`client/recorder.py`, Feature 44), which
falls back to the old form with a recorder older than it. [§10 Runtime flow](10-runtime-flow.md)
shows the calls in order.

| | Value |
|---|---|
| Bus name, interface | `io.github.mamadingleberry.Proccoli.Metrics` |
| Object path | `/io/github/mamadingleberry/Proccoli/Metrics` |
| Session bus | A person's recorder; anyone in the session may call; signals broadcast |
| System bus | The machine recorder (`--system`): only user `proccoli` may own the name; group `proccoli` and root may call; signals sent only to subscribers; `AttachDetail` root only (`data/dbus-system.conf.in`) |
| Which bus a reader uses | The session bus if the name has an owner there, else the system bus if it has one there (`recorder_connection`) |

| Member | Signature | Does / returns |
|---|---|---|
| `Devices()` | `→ s` | JSON list, one object per device: `id`, `kind`, `name`, `description`, `icon`, `properties`, `described`, `sort_name`, `history` (chart lines); a device that failed adds `failed: {message, details}`; GPUs add their own keys |
| `Subscribe()` | `→ ()` | Starts `Readings` for the caller (commits buffered history first); forgotten when the caller leaves the bus. System bus: at most 64 subscribers, else `org.freedesktop.DBus.Error.LimitsExceeded` |
| `Describe()` | `→ s` | The protocol's `devices` message ([PROTOCOL.md](PROTOCOL.md)) |
| `Listen()` | `→ ()` | As `Subscribe`, for the `Message` signal; a caller may ask for both forms |
| `Unsubscribe()` | `→ ()` | Stops both forms |
| `Flush()` | `→ ()` | Writes buffered readings to the history now, before a reader refills its graphs from it |
| `Status()` | `→ s` | The protocol's `status` message: `protocol`, `type`, `version`, `devices`, `subscribers`, `update_interval_ms`, `history`, `writing`, `session` |
| `Retry(s id)` | `→ b` | Rebuilds a failed device; on the system bus once per caller per 10 s (else `false`) |
| `AttachDetail(s id, h stream)` | `→ b` | Hands a GPU the output of a detail source the window started as root (e.g. `intel_gpu_top` through the helper); `false` for a device without one, a bad fd index, or a non-root caller on the system bus ([§7](07-the-gpu-carve-out.md), [Bug 32](bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)) |
| `Readings` | signal `(x time_ms, d monotonic, s readings)` | Each update, to subscribers only (nothing is encoded with none): wall-clock UTC ms, the recorder's monotonic seconds, JSON `{device id: {"snapshot": {...}, "gpu": {...}}}` |
| `DeviceAdded` | signal `(s device)` | One `Devices()` object |
| `DeviceRemoved` | signal `(s id)` | |
| `Message` | signal `(s message)` | A protocol message (`readings` each update, `device-added`, `device-removed`), to `Listen` callers only on the system bus; encoded only while someone listens |
| unknown method | | `org.freedesktop.DBus.Error.UnknownMethod` |

Payloads are JSON strings, not `a{sv}`: they carry `null` and nested
dataclasses. A snapshot is `{"__type__": "CpuSnapshot", …}` from
`devices/snapshot_codec.py`, which decodes only known types, drops
fields it doesn't know and defaults missing ones
([§6 Devices layer](06-devices-layer-monitors-and-snapshots.md)). A GPU's
`gpu` object holds `detail_state`, `detail_message`, `detail_source`,
`detail_note`, `detail_sample` and `processes`. This is Python class
names on the wire, kept for a window older than the protocol; this
release's window reads the protocol
([Feature 43](features/feature-43-a-versioned-readings-protocol.md)).

**Breaking:** removing or renaming a method, signal or argument, or
changing a signature; changing the bus name or path; removing a JSON key
or changing its meaning or type; renaming a snapshot class or field (old
readers drop it silently, so it reads as missing data); tightening the
system-bus policy for group members.

## 4. The privileged helper: `proccoli-helper`

`src/proccoli/helper/proccoli_helper.py`, installed as
`/usr/libexec/proccoli/proccoli-helper` (or `/usr/local/libexec/…`) and
run as root only through `pkexec`, one polkit action per subcommand
(`data/io.github.mamadingleberry.Proccoli.policy`). The client is
`core/privileged.py`. Why and how it's kept small:
[§11.1 Security](11-cross-cutting-concerns.md),
[§8 Processes and Apps](08-processes-and-apps.md),
[Spike 1](spikes/spike-01-security-root-sudo-and-privilege-escalation.md).

| Command | Arguments | Output on stdout |
|---|---|---|
| `signal` | `TERM\|KILL\|STOP\|CONT TARGET...` | `{"ok": [pid…], "failed": [[pid, reason]…]}` (a process already gone counts as ok) |
| `renice` | `TARGET NICE` (−20…19) | same shape |
| `affinity` | `TARGET CPU[,CPU...]` (0…count−1) | same shape |
| `dmidecode` | none | `{"output": "<dmidecode -t 17>", "error": "…"}` or `{"error": …}` |
| `processes` | `[--interval MS] [--once]` (250…10000, default 1000) | A JSON array never closed: `[` then `{"io": {"<pid>": [read_bytes, write_bytes]}},` per interval |
| `gpu-top` | `MS cardN` (MS 100…10000) | `intel_gpu_top -J` relayed as is; the helper stops it when the reader goes away |

A `TARGET` is `PID@STARTTIME` (field 22 of `/proc/PID/stat`): the helper
acts only if the PID is still that process, and signals through a pidfd.
Bare PIDs, PID 1 and the helper's own PID are refused
([Bug 31](bugs/bug-31-one-password-acts-on-any-process-for-minutes.md),
[Bug 30](bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md)).

| Exit | Meaning |
|---|---|
| 0 | Success (or the reader closed the stream) |
| 1 | The operation failed; details in the JSON (`error` or `failed`) or stderr |
| 2 | Unknown command or invalid arguments (usage on stderr) |
| 126 / 127 | `pkexec`: the password prompt was dismissed / not authorized; the client reports it as cancelled |

**Protocol:** the client reads the `PROTOCOL = N` line from the installed
file (no root needed) and sends only what that helper understands: 1
bare PIDs, 2 `PID@STARTTIME`, 3 adds `gpu-top`, 4 refuses bare PIDs.
**Breaking:** removing a command or argument, changing a JSON shape or
exit status, or tightening validation; each needs a new `PROTOCOL` and a
client that still works with the older numbers. The helper is internal:
it exists for the window, not for scripts, and pkexec's exec path pins
it to the installed file.

## 5. Export file formats

*Export Statistics…* (`ui/export.py` → `core/history_export.py`):
[Feature 7](features/feature-07-export-any-part-of-the-history.md),
[Feature 14](features/feature-14-exported-statistics-describe-their-devices.md).
Scopes: `session`, `hour`, `day`, `week`, `all`. It writes a new folder
`proccoli-statistics-YYYYMMDDTHHMMSSZ` (` (2)` … if it exists), never
over existing files; cancelling removes it. The folder is `0700` and its
files `0600`, like the history they come from ([Bug 37](bugs/bug-37-exports-are-readable-by-other-users.md)).

| File | Contents |
|---|---|
| `<device>.csv` | Every reading. RFC 4180, UTF-8, `\r\n`. Columns: `time_utc` (ISO 8601 UTC, milliseconds), then one per reading named `<reading>_<unit word>` (`usage_percent`, `read_bytes_per_second`; `column_name` in `core/history_db.py`); plain decimals, at most 3 places, empty for no reading |
| `<device>-minutes.csv`, `<device>-hours.csv` | Older times, from the summary levels: `<column>_avg`, `_min`, `_max`. Each moment appears in one file only, the most detailed that holds it |
| `devices.csv` | `device_id, name, kind, description, property, value, files`: one row per device and property (long form) |
| `export.json` | `application`, `version`, `scope`, `range` `{start_utc, end_utc}`, `session` (scope `session`), `sessions` (runs; gaps are times nothing recorded), `machine` (`proccoli_version`, OS, kernel, architecture, model; never the host name), `devices` (details, `as_of` `history` or `export`, `since_utc`, `changes`), `files` (`file`, `device`, `name`, `kind`, `level` `detail`/`minutes`/`hours`, `columns` with `reading` and `unit`), `database` when copied |
| `history.sqlite3` | With *Include the History Database* (scope `all` only): a consistent copy (SQLite backup) in the schema of [DESIGN_DB.md](DESIGN_DB.md) |

`<device>` is the device ID with anything but `A-Za-z0-9._-` turned into
`-` (`gpu-0000:02:00.0` → `gpu-0000-02-00.0`). A network card's
`Hardware Address` is left out unless `export-hardware-addresses` is on.

**Breaking:** renaming or removing a column, file or `export.json` key;
changing the time format, units, separators or encoding; changing how
device IDs map to file names. Adding a column or key is not. The database
copy follows the schema's own rules ([DESIGN_DB.md](DESIGN_DB.md)).

## 6. The machine recorder's settings: `/etc/proccoli/recorder.conf`

An INI key file (`configparser`, no interpolation) read by
`proccoli --system` at start (`core/machine_config.py`; the shipped file
is `data/recorder.conf`). Restart `proccoli-system.service` after a
change. Windows that follow the machine recorder show these read-only
([Feature 25](features/feature-25-a-recorder-for-the-whole-machine.md),
[Feature 51](features/feature-51-layered-settings-for-every-program.md)).

| Section `[Recorder]` key | Values | Default |
|---|---|---|
| `update-interval` | `1-second`, `2-seconds`, `3-seconds`, `5-seconds`, `10-seconds` | `1-second` |
| `history-max-size` | Whole MiB, 16…4096 | `512` |
| `history-detail-hours` | Whole hours of full detail before minute averages, 1…168 | `24` |

A missing file, section or key gives the default; an unreadable file, or
a value not allowed, is logged and its default used. `history` is always
on for the machine recorder. Unknown keys are ignored.

**Breaking:** renaming or removing a key or section, removing an allowed
value, narrowing a range, or changing a default's meaning (an
administrator's file would silently fall back to defaults).

## 7. The browser view's HTTP interface

Served by `proccoli --web` (`src/proccoli/web/`) on `127.0.0.1`, port
8737 by default, for the page it serves and nothing else
([Feature 16](features/feature-16-a-web-gui-hosted-locally.md)). Every
request passes `web/access.py`'s `Gate` first: `Host` must be
`127.0.0.1:PORT` or `localhost:PORT`, an `Origin` (when sent) the same,
and the method `GET` or `HEAD`; else 403 or 405. Every reply carries a
`Content-Security-Policy` (`default-src 'none'`, scripts, styles and
fetches from this origin only), `X-Frame-Options: DENY`, `nosniff` and
`no-referrer`.

| Path | Needs | Answer |
|---|---|---|
| `/` | | The page (`web/static/index.html`) |
| `/static/<name>` | | One of the page's files by name (`app.js`, `chart.js`, `style.css`, `guide.css`); anything else 404 |
| `/guide/` | | The user guide's index, as HTML made from `USER-GUIDE.md` (no script); `/guide` redirects here; 404 *The user guide isn't installed.* without it ([Feature 75](features/feature-75-the-user-guide-from-the-app.md)) |
| `/guide/<page>` | | A topic page by name (`devices`, `browser`…: the files in `user-guide/`); anything else 404 |
| `/guide/readme` | | The README, from the copy installed with the guide; its `docs/…` links go to the guide's pages and pictures, the rest to GitHub at the version's tag ([Bug 46](bugs/bug-46-the-user-guides-readme-link-goes-to-github.md)) |
| `/guide/screenshots/<file>` | | A picture the guide shows, by name (`image/png`); anything else 404 |
| `/api/session` | `X-Proccoli-Token: <the code>` | 204 with `Set-Cookie: proccoli=<a random value kept in the server's memory>; Path=/; Max-Age=43200; HttpOnly; SameSite=Strict`, and a new code in the file (each code signs in once: [Bug 48](bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md)); 401 otherwise |
| `/api/devices` | the cookie | `{"running": bool, "devices": [the recorder's Devices() entries]}` |
| `/api/history?range=5m\|1h\|24h\|7d` | the cookie | `{"start": ms, "step": ms, "devices": {id: {"name", "kind", "values": [percent or null, …]}}}`: 120 averages across the range (an unknown range is `1h`), from the history read-only |
| `/api/processes` | the cookie | `{"processes": [{"pid", "name", "user", "cpu", "memory", "gpu"}, …]}`: the ten busiest by processor; read only while asked for |
| `/api/live` | the cookie | `text/event-stream`: a `devices` event (as `/api/devices`), then a `readings` event per update (the protocol's `readings` message, as the recorder sent it) |

The sign-in code is `$XDG_STATE_HOME/proccoli/web-token` (`0600`),
created on first use and replaced at each sign-in, so an address works
once. A cookie lasts 12 hours or until the browser view stops, whichever
is sooner.

**Breaking:** removing or renaming a path or a JSON key the page reads,
or changing the default port (a bookmark or `--url` in a script would
miss). The page and the server ship together, so the JSON may change
with them; other readers should use D-Bus (§3).

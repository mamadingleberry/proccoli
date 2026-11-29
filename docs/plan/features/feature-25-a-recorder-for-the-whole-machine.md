# Feature 25: A recorder for the whole machine

Design note: [design/features/feature-25-a-recorder-for-the-whole-machine.md](../../design/features/feature-25-a-recorder-for-the-whole-machine.md)

*🚧 In progress.* Settled with the user (2026-11-29); F25.1–F25.2 built. Option C of
[Feature 22](feature-22-recording-from-boot.md), kept for later (Feature
22 was built as option A, lingering offered per person).

**Goal:** one recorder that runs from boot for the whole machine,
whoever is logged in, with one history every window reads: no gaps at
boot or between people, and a single history for a server or for the
Web GUI ([Feature 16](feature-16-a-web-gui-hosted-locally.md),
[Feature 17](feature-17-the-web-gui-for-machines-on.md)).

**Sketch (first draft):** a system unit (`proccoli-system.service`)
running as its own user (`DynamicUser=`, `StateDirectory=proccoli`),
writing `/var/lib/proccoli/history.sqlite3`. Windows read it read-only,
as they read the per-user history now, and per-user recorders stand down
while it runs (the same "another one serves" exit as Bug 15, keyed on
the system bus name). *(Superseded in part: `DynamicUser=` can't share
the history with a group; see* Found while settling *below.)*

## Settled with the user (2026-11-29)

1. **Settings:** machine-wide, in a file in `/etc`:
   `/etc/proccoli/recorder.conf`, edited by an administrator. Preferences
   shows the values it uses read-only, with a note that they apply to the
   whole machine.
2. **Other users' processes:** totals only. The recorder keeps full
   detail for its own and system processes. Other users' processes count
   towards the totals, with their names but not their command lines. No
   extra rights (no `CAP_SYS_PTRACE`).
3. **Who may read the history:** members of a `proccoli` group, added on
   install, like `docker` or `lpadmin`. Everyone else keeps their own
   history.
4. **Both at once:** a person's own recorder stands down while the
   machine recorder runs. Their old history stays on disk, and the
   window shows it for the times before the machine recorder started.

## Found while settling

- **A fixed system user, not `DynamicUser=`.** With `DynamicUser=`,
  systemd keeps the state directory under `/var/lib/private/`, which is
  `0700` root, so no group can read it. The package adds a `proccoli`
  system user and group instead (`adduser --system --group`), and the
  unit runs as them with `StateDirectory=proccoli` and
  `StateDirectoryMode=0750`.
- **Read-only readers of a WAL database.** Group members can only read,
  but SQLite in WAL mode normally needs readers to write the `-shm` file.
  SQLite 3.22 and later can read a WAL database with no write access as
  long as the `-wal` and `-shm` files exist and are readable. The first
  step proves this on the platform floor before anything else is built.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F25.1 ✅ | `HistoryDb` read-only: open a WAL history whose files and directory the reader can't write | A copy owned by another uid in a `0750` directory (or `chmod a-w` in a temp dir) reads the same buckets as the writer sees; also with the recorder stopped |
| F25.2 ✅ | `core/machine_config.py`: read `/etc/proccoli/recorder.conf` (update interval, history size, detail hours) through `SysRoot`, defaults when it's missing, a value out of range logged and replaced | Unit tests on fixture files: missing, valid, bad values |
| F25.3 | `MetricsContext` for the machine: `proccoli --system` takes its settings from F25.2 and writes `/var/lib/proccoli/history.sqlite3` | Unit: the context's paths and settings with `--system` |
| F25.4 | Processes: for other users' processes the recorder keeps the name and totals but no command line | Unit with a fixture `/proc` of two uids |
| F25.5 | The system bus: own `…Proccoli.Metrics` on the system bus; a D-Bus policy (`data/dbus-system.conf`) lets the `proccoli` user own it and the `proccoli` group call it | `Gio.TestDBus`: a client reads `Devices()`; the policy file passes `dbus-daemon --config-file` parsing |
| F25.6 | Per-user recorders stand down while the machine recorder serves (the Bug 15 exit, keyed on the system bus name); the window prefers the machine history and shows the user's own for earlier times | Unit: with a fake system-bus owner the per-user recorder exits cleanly; the window's history store merges both by time |
| F25.7 | Packaging: `proccoli-system.service` (`User=proccoli`, hardening: `ProtectSystem=strict`, `ProtectHome=yes`, `NoNewPrivileges=yes`, `StateDirectory=proccoli`, `StateDirectoryMode=0750`), postinst adds the user and group, `split.py` puts it in the `proccoli` package, off until enabled | `systemd-analyze verify` on the unit; `tests/test_static.py` checks the split |
| F25.8 | Preferences: when the machine recorder serves, the recorder rows show its settings read-only with a note; the user guide gets a section for administrators | UI smoke test with a fake machine recorder |

## Found while doing it

- **F25.1:** with the recorder running, a reader with no write access
  reads through the recorder's `-wal` and `-shm` (SQLite 3.45.1 here).
  Once the recorder closes the history, SQLite removes those files and a
  plain read-only open fails ("attempt to write a readonly database"), so
  `HistoryDb` falls back to `immutable=1`: a snapshot that never sees new
  readings. `HistoryDb.immutable` says so, and F25.6 opens it again when
  the machine recorder starts. Tests: `ReadOnlyFolderTest` in
  `tests/test_history_store.py`.
- **F25.2:** `core/machine_config.py` reads the update interval and the
  history's limits. The adaptive speeds (*Very Slow* to *Very Fast*) are
  left out, because they follow a window's activity and the machine
  recorder has none. Tests: `tests/test_machine_config.py`.

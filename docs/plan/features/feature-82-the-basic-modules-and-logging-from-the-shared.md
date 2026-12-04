# Feature 82: The basic modules and logging from the shared library

Design note: [design/features/feature-82-the-basic-modules-and-logging-from-the-shared.md](../../design/features/feature-82-the-basic-modules-and-logging-from-the-shared.md)

*✅ Built (2026-12-03); in Unreleased.*

**Asked for (2026-12-03):** the migration's step M2 (the library's `docs/app_migrations/MIGRATION_PROCCOLI.md`), chosen as "Start M2's first piece". Done "one pane/menu/menu entry at a time", with a build for the user to check after each piece.

**Goal:** Proccoli's basic modules and its logging come from the shared library, so fixes to them reach every app; Proccoli works and logs as before.

**Decided:**
- 2026-12-03: one module a piece, smallest and identical first; a build for the user after each (the user, for the migration).

## Steps

Each piece: Proccoli imports the module from `mamadingleberry_app.core`, drops its own, keeps the tests the library doesn't have (pointed at the library's), then `make check`, `make deb` and the install commands.

| Step | Create / change | Test |
|---|---|---|
| F82.1 ✅ | `core/textsafe.py` (the same in both) | `test_hardening`'s `printable` and `single_line` tests, on the library's |
| F82.2 ✅ | `core/connections.py` (the same) | its tests |
| F82.3 ✅ | `core/sysroot.py` (the same) | its tests |
| F82.4 ✅ | `core/jsonstream.py` | its tests |
| F82.5 ✅ | `core/ticker.py` | its tests |
| F82.6 ✅ | `core/units.py` | its tests |
| F82.7 ✅ | `core/applog.py`, `runtime.py`, `watchdog.py`: the app's name and log folder as arguments | Proccoli's log lines read as before |
| F82.8 ⏸️ | CI checks out the library (with a read-only key while it's private) | CI runs the tests that need it |

## Found while doing it

- The library has no tests of its own for `textsafe`; Proccoli's stay, on the library's functions, until the library takes them.
- The library has the same `Connections` tests, so Proccoli's own (its `test_connections.py`) went with the module.
- Tests that start Proccoli in a child process with `PYTHONPATH` set by hand (the pseudo-terminal watch session, the recorder installed alone) lost the library; `tests/helpers.py`'s `with_app_library()` and `app_library_path()` add its folder.
- CI fails from this step on: it has no library (its repository is private), and Proccoli now imports it. F82.8 needs a read-only key for CI, or the library made public: the user's decision. 2026-12-03: left failing for now (the user); F82.8 waits on that decision and goes with Feature 81's F81.3, so Feature 82 closed without it.
- CI runs only on pull requests to `main`, so this PR, based on Feature 81's branch, has no checks until that merges.
- The library's `ticker` leaves out the old *Refresh Speed* nicks. Only the window carries them over (`settings.migrate()`), so the recorder could still read one in `intel-gpu-top-interval`: `REFRESH_SPEED_TO_INTERVAL` moved to `core/settings.py`, and the Intel reader maps through it (`test_gpu`'s `test_an_old_refresh_speed_keeps_its_interval`, red on the library's `interval_for` alone).
- 2026-12-03: `test_standards`' release-notes check failed against the plugin's working copy (`../mamadingleberry-claude-skills`, its Feature 181 being written in another session); with `SKILLS_DIR` on the installed 1.40.0-dev it passes. Not this Feature's: it's the plugin's next upgrade.
- The library's logging takes the logger as an argument, where Proccoli's defaulted to `proccoli` and `proccoli.performance`; `Runtime` and `StallWatchdog` too. Proccoli's own part is `core/logs.py`; the static settings-keys test learned the three log keys from its `SETTINGS_KEYS`, since only the library reads them now.

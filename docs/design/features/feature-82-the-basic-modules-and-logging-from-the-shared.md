# Feature 82: The basic modules and logging from the shared library

Plan: [plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md](../../plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md)

*✅ Built (2026-12-03); in Unreleased.*

### Context

[Feature 81](feature-81-the-mamadingleberry-app-library-as-a-dependency.md) made the `mamadingleberry-app` package a dependency. This is the first step that imports from it: the modules the library's migration guide calls *the basics* (`units`, `textsafe`, `ticker`, `connections`, `jsonstream`, `sysroot`) and logging (`applog`, `runtime`, `watchdog`).

### Decision

Proccoli imports each from `mamadingleberry_app.core` and deletes its own copy; no shim module is left behind, so there is one place each lives. They're all display-free, so the recorder can import them (`test_static.InstallSplitTest` still holds: nothing from `mamadingleberry_app.ui`). A test of Proccoli's that the library doesn't have stays, pointed at the library's function.

### How each piece moved

- **`textsafe`:** the same in both; imported by `core/applog.py` and `watch/client.py`.

- **`connections`:** the same in both; imported by 18 modules (the window, pages, GPU backends, the recorder and `core/applog.py`). The library's tests cover it, so Proccoli's went.
- **`sysroot`:** the same in both, tests included; imported by 16 modules (every device reader, the process tables, the GPU backends, the watch and web views) and most tests, through `tests/helpers.py`. The seam is unchanged: `context.build_context()` still injects a `SysRoot`.
- **`jsonstream`:** the code is the same; only the comments differ (the library's name no tool). It parses `intel_gpu_top -J` and the privileged helper's output (`core/runner.py`). The library's eight tests are Proccoli's `test_igt_jsonstream.py`, so that file went; the security threat table (T11) now cites the library's. Its 1 MiB cap per object stays a security control, so a change to it in the library needs Proccoli's security review.
- **`ticker`:** the library's adds a settings key to `follow()` and an `unfollow()`, and leaves out the old *Refresh Speed* nicks, which are Proccoli's history. `REFRESH_SPEED_TO_INTERVAL` is in `core/settings.py` now, beside `migrate()`, its one other user; the Intel reader maps `intel-gpu-top-interval` through it because the recorder doesn't run `migrate()`. Proccoli's `tests/test_ticker.py` keeps one test of its own: every `update-interval` nick in its schema has milliseconds in the library's table.
- **`units`:** the library's shows NaN and infinity (a sensor's error) as no reading, as it shows `None`, where Proccoli's printed "nan"; and formats a plain `B` series. That's the one change a user could see in M2's basics. The library's 17 tests include Proccoli's 15, so `tests/test_units.py` went; 50 modules import it.
- **Logging (`applog`, `runtime`, `watchdog`):** the library's take the app's folder, the program's name and the logger as arguments. `core/logs.py` holds what's Proccoli's: the `proccoli` folder under `$XDG_STATE_HOME`, a file per program (`proccoli-gui.log`, `proccoli.log`), the `proccoli` logger every module's `getLogger(__name__)` sits under, `proccoli.performance` for the performance log, and `SETTINGS_KEYS`, the three schema keys the library reads (`log-level`, `log-max-size`, `log-performance-interval`). The window, the recorder, `context.build_context()` and `watch`'s log list go through it; the recorder's console logging comes from the library's `runtime.console_logging`. Stalls now log on `proccoli.watchdog` as before; an uncaught exception logs on `proccoli` where it was `proccoli.core.runtime`. The line format, the 0600 file in a 0700 folder and the rotation are the library's, and the same. The library's tests cover the three modules, so Proccoli's went; `tests/test_logs.py` checks the paths, the loggers, the keys and a line written through the window's runtime.
- **Tests in a child process:** a test that sets `PYTHONPATH` itself adds the library's folder with `helpers.with_app_library()`; the staged install test appends it, as the installed `mamadingleberry-app` package would be.

**Project overview window:** nothing; it's the plugin's.

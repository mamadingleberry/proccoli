# Feature 82: The basic modules and logging from the shared library

Plan: [plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md](../../plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md)

*In progress.*

### Context

[Feature 81](feature-81-the-mamadingleberry-app-library-as-a-dependency.md) made the `mamadingleberry-app` package a dependency. This is the first step that imports from it: the modules the library's migration guide calls *the basics* (`units`, `textsafe`, `ticker`, `connections`, `jsonstream`, `sysroot`) and logging (`applog`, `runtime`, `watchdog`).

### Decision

Proccoli imports each from `mamadingleberry_app.core` and deletes its own copy; no shim module is left behind, so there is one place each lives. They're all display-free, so the recorder can import them (`test_static.InstallSplitTest` still holds: nothing from `mamadingleberry_app.ui`). A test of Proccoli's that the library doesn't have stays, pointed at the library's function.

### How each piece moved

- **`textsafe`:** the same in both; imported by `core/applog.py` and `watch/client.py`.

- **`connections`:** the same in both; imported by 18 modules (the window, pages, GPU backends, the recorder and `core/applog.py`). The library's tests cover it, so Proccoli's went.
- **`sysroot`:** the same in both, tests included; imported by 16 modules (every device reader, the process tables, the GPU backends, the watch and web views) and most tests, through `tests/helpers.py`. The seam is unchanged: `context.build_context()` still injects a `SysRoot`.
- **`jsonstream`:** the code is the same; only the comments differ (the library's name no tool). It parses `intel_gpu_top -J` and the privileged helper's output (`core/runner.py`). The library's eight tests are Proccoli's `test_igt_jsonstream.py`, so that file went; the security threat table (T11) now cites the library's. Its 1 MiB cap per object stays a security control, so a change to it in the library needs Proccoli's security review.
- **Tests in a child process:** a test that sets `PYTHONPATH` itself adds the library's folder with `helpers.with_app_library()`; the staged install test appends it, as the installed `mamadingleberry-app` package would be.

**Project overview window:** nothing; it's the plugin's.

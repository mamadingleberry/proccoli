# Feature 82: The basic modules and logging from the shared library

Plan: [plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md](../../plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md)

*In progress.*

### Context

[Feature 81](feature-81-the-mamadingleberry-app-library-as-a-dependency.md) made the `mamadingleberry-app` package a dependency. This is the first step that imports from it: the modules the library's migration guide calls *the basics* (`units`, `textsafe`, `ticker`, `connections`, `jsonstream`, `sysroot`) and logging (`applog`, `runtime`, `watchdog`).

### Decision

Proccoli imports each from `mamadingleberry_app.core` and deletes its own copy; no shim module is left behind, so there is one place each lives. They're all display-free, so the recorder can import them (`test_static.InstallSplitTest` still holds: nothing from `mamadingleberry_app.ui`). A test of Proccoli's that the library doesn't have stays, pointed at the library's function.

### How each piece moved

- **`textsafe`:** the same in both; imported by `core/applog.py` and `watch/client.py`.

**Project overview window:** nothing; it's the plugin's.

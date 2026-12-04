# Feature 81: The mamadingleberry-app library as a dependency

Plan: [plan/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md](../../plan/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md)

*🚧 In progress.*

### Context

The migration's first step (M1) was to copy the library's `src/mamadingleberry_app/` into Proccoli's tree, as the library's Feature 1 decided. The user asked for a real dependency instead.

### Options

| Option | For | Against |
|---|---|---|
| A synced copy in Proccoli's tree | Proccoli builds from one checkout into its two `.deb`s; nothing new to install | Two copies to keep in step (a test guards against edits) |
| *A `.deb`, `mamadingleberry-app` (chosen)* | One copy on a system, shared by every app; Proccoli's tree holds only Proccoli | The library must be packaged and released first; three files to install for each build; `make run` and CI need the library on the path |
| A git submodule | The exact version pinned | Extra steps to clone; the `.deb` build must include it |
| pip | | Proccoli installs nothing from pip; Ubuntu 24.04 refuses pip into the system Python |

### Decision

A `.deb` named `mamadingleberry-app`, by the user on 2026-12-03. The library builds it (`make deb`, its Feature 36); it installs `mamadingleberry_app` (`core`, `ui`, `term`, `testing`, `mockdata`; `term` because `testing` imports it) into `/usr/lib/python3/dist-packages`, where the installed programs' `python3` finds it with no change to their launchers. From a checkout, the Makefile puts `../mamadingleberry-app/src` on `PYTHONPATH` first when it's there, so `make run` and the tests use the library's newest code; the tests that need the library skip with a reason when there's none. `proccoli` and `proccoli-gui` both depend on it at the version in `packaging/app-library.txt`. The recorder still never imports `mamadingleberry_app.ui`, so it needs no display even though the package carries the `ui` half.

**Access:** the library's repository is private (kept so for now, the user, 2026-12-03), while Proccoli's is public. Until that changes, the packages build and install on this machine only, CI skips `test_app_library`, and no Proccoli release carries the dependency.

**Project overview window:** nothing; it's the plugin's.

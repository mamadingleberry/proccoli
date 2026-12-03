# Feature 81: The mamadingleberry-app library as a dependency

Plan: [plan/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md](../../plan/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md)

*Open: waiting on the library's package.*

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

A `.deb` named `mamadingleberry-app`, by the user on 2026-12-03. The library builds it and attaches it to its GitHub release; it installs `mamadingleberry_app` (`core`, `ui`, `testing`, `mockdata`) into `/usr/lib/python3/dist-packages`. `proccoli` and `proccoli-gui` both depend on it at the version in `packaging/app-library.txt`. The recorder still never imports `mamadingleberry_app.ui`, so it needs no display even though the package carries the `ui` half.

**Project overview window:** nothing; it's the plugin's.

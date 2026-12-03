# Feature 81: The mamadingleberry-app library as a dependency

Design note: [design/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md](../../design/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md)

*Open: waiting on the library's package.*

**Asked for (2026-12-03):** the migration to the shared library, its step M1 (the library's `docs/app_migrations/MIGRATION_PROCCOLI.md`): "prioritize migrating to the standard mamadingleberry-app UI library". Asked why not a dependency rather than a copy: "why cant it reference it as a dependency rather than copying the code?"; then chose a `.deb` dependency, and "Let's rename the deb package to simply mamadingleberry-app".

**Goal:** Proccoli runs on the shared library, installed as its own package, so every app gets the same fixes from one place.

**Decided:**
- 2026-12-03: a `.deb` dependency named `mamadingleberry-app`, not the synced copy Feature 1 of the library chose (the user, after the trade-offs: a third file to install, the library packaged and released first, the library on the path for `make run` and CI).
- 2026-12-03: what the library holds for Proccoli: `core`, `ui`, `testing` and `mockdata`; the demos and `term` aren't needed (the user, for the copy; carried over to the package).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F81.0 | In the library: a `.deb`, `mamadingleberry-app_<version>_all.deb`, released with its tag | The library's own |
| F81.1 | `packaging/app-library.txt`: the library version Proccoli needs; `proccoli` and `proccoli-gui` `Depends: mamadingleberry-app (>= that)` | `test_packaging`: the control files name it |
| F81.2 | `make run`, `make test`, `make check` find the library: the installed one, or `../mamadingleberry-app/src` (`APP_LIBRARY=`) | A test that the library found is at least that version |
| F81.3 | CI checks out the library at that tag | CI passes |
| F81.4 | The recorder never imports `mamadingleberry_app.ui` | `test_static` |
| F81.5 | Docs: technology decisions, architecture, the README's and user guide's install lines | `make check`; `make deb` and the install commands |

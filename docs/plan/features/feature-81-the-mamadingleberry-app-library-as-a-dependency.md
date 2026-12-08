# Feature 81: The mamadingleberry-app library as a dependency

Design note: [design/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md](../../design/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md)

*🚧 In progress.*

**Where it stands:** The package is built; CI and the install steps wait on how people get it.

**Asked for (2026-12-03):** the migration to the shared library, its step M1 (the library's `docs/app_migrations/MIGRATION_PROCCOLI.md`): "prioritize migrating to the standard mamadingleberry-app UI library". Asked why not a dependency rather than a copy: "why cant it reference it as a dependency rather than copying the code?"; then chose a `.deb` dependency, and "Let's rename the deb package to simply mamadingleberry-app".

**Goal:** Proccoli runs on the shared library, installed as its own package, so every app gets the same fixes from one place.

**Decided:**
- 2026-12-03: a `.deb` dependency named `mamadingleberry-app`, not the synced copy Feature 1 of the library chose (the user, after the trade-offs: a third file to install, the library packaged and released first, the library on the path for `make run` and CI).
- 2026-12-03: the library's repository stays private for now (the user): builds on this machine only; Proccoli isn't released with this change, and the install steps wait until that changes.
- 2026-12-08: CI reaches the private library with a read-only deploy key (the user); the install steps (F81.5) still wait on the repository going public.
- 2026-12-03: what the library holds for Proccoli: `core`, `ui`, `testing` and `mockdata`; the demos and `term` aren't needed (the user, for the copy; carried over to the package).

**Found:** the library's repository is private while Proccoli's is public, so people can't download its package yet, and CI can't check it out without a key.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F81.0 ✅ | In the library (its Feature 36): `make deb` builds `mamadingleberry-app_<version>_all.deb` with `core`, `ui`, `term`, `testing` and `mockdata` | The library's `test_packaging` |
| F81.1 ✅ | `packaging/app-library-version` (`0.5.1`): the library version Proccoli needs; `proccoli` and `proccoli-gui` `Depends: mamadingleberry-app (>= that)` | `test_packaging.DebTest.test_both_need_the_app_library` |
| F81.2 ✅ | `make run`, `make test`, `make check` find the library: `../mamadingleberry-app/src` first when it's there (`APP_LIBRARY=`), else the installed package | `test_app_library`: the library found is at least that version, and its `core` loads no GTK (skipped where there's no library) |
| F81.3 ✅ | CI checks out the library at that tag with a read-only deploy key (`APP_LIBRARY_DEPLOY_KEY`), since the library's repository is private | `test_app_library`: the workflow checks out the needed tag, and a missing library fails on CI instead of skipping |
| F81.4 ✅ | The recorder never imports `mamadingleberry_app.ui` | `test_static.InstallSplitTest` (every form of the import) |
| F81.5 | Docs: technology decisions ✅; the README's and the user guide's install steps once people can download the library's package | `make check`; `make deb` and the install commands |

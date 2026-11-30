# Bug 44: A test run replaces the release's packages

Plan: [plan/bugs/bug-44-a-test-run-replaces-the-releases-packages.md](../../plan/bugs/bug-44-a-test-run-replaces-the-releases-packages.md)

*Fixed (2026-11-30); ships in the next release.*

### Cause

`DebTest` (`tests/test_packaging.py`) runs `packaging/build-deb.sh` with
`PROCCOLI_DEB_VERSION` set to `__version__`, so its packages have the
release's names, and the script always writes to the checkout's `dist/`.
After a release, `dist/` holds the release's packages and checksums,
which the GitHub release attaches. The next `make test` from a later
tree builds that tree's code under the same names and overwrites them. A
plain build (`make deb`) is safe: `deb_version.py` gives work in progress
its own `+dev` version.

Found when publishing v1.3.0: `dist/` held packages built at 20:51 UTC by
`make test` from the unreleased tree (with the browser view and the
protocol), named `1.3.0`, with matching checksums. The release was
published from a fresh build of the tag instead.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | `build-deb.sh` writes to `PROCCOLI_DEB_DIST` (default `dist`); `DebTest` builds into a temporary folder | Tests never touch `dist/`; the release steps and `make deb` don't change | One more variable |
| 2 | Tests force a `+test` version instead of `__version__` | No script change | The test exists to check the release's own names and fields; still writes into `dist/` |
| 3 | Tests save `dist/` and put it back | No script change | A failed or interrupted run still loses the release's files |

### Decision

Option 1, by the user (2026-11-30: "Fix the dist/ bug"). The staging
folder (`build/deb`) moves next to the output for the same reason: a
test run no longer shares any folder with a real build.

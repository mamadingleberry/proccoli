# Bug 44: A test run replaces the release's packages

Design note: [design/bugs/bug-44-a-test-run-replaces-the-releases-packages.md](../../design/bugs/bug-44-a-test-run-replaces-the-releases-packages.md)

*Fixed (2026-11-30); ships in the next release.*

**Seen (2026-11-30):** when publishing v1.3.0, the `.deb` files and
checksums in `dist/` weren't the tag's: `make test` had rebuilt them from
the unreleased tree under the name `1.3.0`. The release was published
from a fresh build of the tag, checked twice byte for byte.

**Cause:** the package test builds with the release's version and the
script always writes to `dist/` (the design note has the detail).

## Steps

| Step | Create / change | Test |
|---|---|---|
| B44.1 | `packaging/build-deb.sh`: write to `PROCCOLI_DEB_DIST` (default `dist`), staging beside it | `test_a_test_build_leaves_dist_alone` |
| B44.2 | `tests/test_packaging.py`: `DebTest` builds into a temporary folder | the same |

## Regression test

`tests/test_packaging.py` `DebTest.test_a_test_build_leaves_dist_alone`:
notes `dist/`'s files (names, sizes, times) before the class builds, and
checks they're unchanged after. It failed before the fix (the build
rewrote `dist/`), passes after, and fails again with the fix reverted.
Two other `DebTest` tests read `dist/` too; they now read the test's own
folder.

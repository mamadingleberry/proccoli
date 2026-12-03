# Feature 78: Smaller test modules with shared UI test setup

Design note: [design/features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md](../../design/features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md)

*Open.*

**Asked for (2026-12-02):** the refactoring audit's finding A ([Spike 12](../spikes/spike-12-refactoring-audit.md)); the user chose to log it.

**Goal:** Tests that are quicker to read and change: no test module over 600 lines, and the UI tests' window, context and settings set up once in `tests/helpers.py` rather than in each module. No change users see.

**Decided:** 2026-12-02: logged as its own Feature, before Feature 79 (so 79's test changes are smaller). Light: no test is weakened or dropped; the count of tests stays the same.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F78.1 | Shared UI test setup in `tests/helpers.py` (the window, context and settings each UI module builds alike) | Each UI module uses it; `make ui-test` passes with the same count |
| F78.2 | `test_history_store.py` (1315 lines) and `test_ui_dialogs.py` (1292) split by subject | `refactor_check.py --audit`: neither over 600; same test count |
| F78.3 | `test_gpu.py` (829), `test_watch.py` (764), `test_packaging.py` (739), `test_ui_pages.py` (700) split by subject | As above |
| F78.4 | `tests/ui/shoot.py`'s `shoot()` (132 lines) broken into steps | `make screenshots` gives the same scenes |

## Found while doing it

- *Default: nothing yet.*

# Spike 21: Refactoring audit

Plan: [plan/spikes/spike-21-refactoring-audit.md](../../plan/spikes/spike-21-refactoring-audit.md)

*✅ Answered (2026-12-03): light refactoring done; nothing new for a Feature.*

## Looked at

- `refactor_check.py --audit` from the software-engineering plugin
  1.40.0-dev over every tracked source file: 60 lines a function, 600 a
  file, flagged from 80%; clones from 6 lines alike.
- The code at each finding new since
  [Spike 12](spike-12-refactoring-audit.md), and the remaining ones
  against Features 78, 79 and 46.

## Findings

| Check | Before | After the light refactoring |
|---|---|---|
| Limits | FAIL: 42 | FAIL: the same items, `window.py` back under 600 |
| Clones | FAIL: 44 | FAIL: 39 |
| Settings | PASS | PASS |
| Skill scripts | FAIL: 8 | FAIL: 7 (the plugin's own scripts, as in Spike 12) |

| Finding | Done | Why |
|---|---|---|
| `ui/window.py` at 608 lines, over 600: Feature 83 added the theme factory there | **Light, done:** `new_theme()` and `THEME_SETTINGS` moved to `ui/style.py`, beside Proccoli's CSS; `app.py`, `tests/ui/shoot.py` and the tests import them from there (597 lines now) | The look belongs with the look; the window only calls it |
| `proccoli-engineer`'s `SKILL.md` names `ui/compat.py`, which Feature 83 removed | **Light, done:** it names the library's `mamadingleberry_app.ui.compat` | A stale name sends readers to a missing file |
| The private-bus test setup (`setUpClass`, `tearDownClass`) copied into `test_client`, `test_watch`, `test_remote` and `test_protocol`, and `serve()` (a recorder on the bus, reading the Renoir fixture) into the first two | **Light, done:** `helpers.PrivateBusTest` holds the bus; `test_metrics_service.RecorderBusTest` adds `serve()`; the four classes inherit them, and the imports left unused went | Four copies of one fixture; the same 1589 tests run |
| The other 7 *skill scripts* findings | None | The plugin's scripts, outside this repository |
| UI test modules building their window, context and settings alike; test modules over 600 (`test_watch.py` now 750); `shoot()` (135) | Already [Feature 78](../features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md) | Heavy, and planned |
| Source files and functions over the limit (`history_store.py` 664, `graph.py` 654, `build_context()`, the Preferences, Overview, Table and sidebar constructors, `_draw_plot()`, `read_sample()`, `graph_hover` `draw()`) | Already [Feature 79](../features/feature-79-oversized-source-modules-and-functions-split.md) | Heavy, and planned; none new |
| The GPU backends' and views' alike blocks; the table and Intel clients' column setup | Already step F46.5 of [Feature 46](../features/feature-46-display-free-views-shared-by-every-front-end.md) | An interface change |
| Files and functions between 80% and 100% (`window.py` 597, `sidebar.py` 596, `overview.py` 586, `export_range()` 60) | None now | Under the limit; M4 moves chart code out of Proccoli, which should lower several |

## Options

| Option | For | Against |
|---|---|---|
| **A: Nothing new; go on with M4** | Every heavy finding is already planned; the migration's next step shrinks the chart and page code | `window.py` and `sidebar.py` stay near the limit |
| **B: A Feature for `window.py` and `sidebar.py`** | Room before they pass 600 | Feature 79 and the migration already touch both |

**Recommendation:** A.

## Answer

2026-12-03: A, nothing new to log: the user chose to start M4 next, and the light refactoring above is done.

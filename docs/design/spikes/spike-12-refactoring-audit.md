# Spike 12: Refactoring audit

Plan: [plan/spikes/spike-12-refactoring-audit.md](../../plan/spikes/spike-12-refactoring-audit.md)

*✅ Answered: light refactoring done; Features 78 and 79 logged, and the GPU clones added to Feature 46.*

## Looked at

- `refactor_check.py --audit` from the software-engineering plugin
  1.31.0 (the project is still on 1.20.1-dev, whose script has no
  audit), over all 307 tracked source files: limits 60 lines a function,
  600 a file, flagged from 80%; clones from 6 lines alike. A tool's
  count: each finding was read before acting on it.
- The code at each source finding.

## Findings

| Check | Result |
|---|---|
| Limits | FAIL: 51 files or functions at 80% or more; 22 over the limit |
| Clones | FAIL: 67 pairs; 61 in the tests, 6 in `src/` |
| Settings | PASS |
| Skill scripts | FAIL: 8 names in `proccoli-engineer`'s `SKILL.md` not found |

| Finding | Done | Why |
|---|---|---|
| `pump()` (run the main loop until a condition) copied into `test_gpu.py`, `test_system.py`, `test_metrics_service.py`, `test_ui_pages.py`, `test_ui_shell.py`, and `helpers.py` holding two versions | **Light, done:** each test imports `helpers.pump` or `pump_until`; `pump_until` is now `pump` with a 5 s default; the imports left unused went | Six copies of one loop; the timeouts each file relied on stay the same |
| The skill and `ui/sidebar_arrangement.py`'s docstring name `ui/sidebar_order.py`, which is gone (only a stale `.pyc` is left) | **Light, done:** both name `ui/reorder.py`, the display-free module that works out the order | A stale name sends readers to a missing file |
| The other 7 *skill scripts* findings (`check_forge.py`, `work_log.py`, `vendor.py`…) | None | The plugin's scripts, not this repository's: the check looks only here |
| The remaining 55 test clones: each UI test module builds its window, context and settings the same way | Proposed: Feature A | Shared fixtures across 10 modules change many tests at once: heavy |
| Test modules over 600 lines: `test_history_store.py` (1315), `test_ui_dialogs.py` (1292), `test_gpu.py` (829), `test_watch.py` (764), `test_packaging.py` (739), `test_ui_pages.py` (700); `tests/ui/shoot.py`'s `shoot()` (132 lines) | Proposed: Feature A | Already over before this change: heavy |
| Source files over 600: `ui/widgets/graph.py` (653), `core/history_store.py` (644) | Proposed: Feature B | Heavy: splitting a module moves its interface |
| Source functions over 60: `PreferencesDialog._builders()` (116) and two `__init__`s in `preferences.py` (65, 72), `build_context()` (80), `OverviewPage.__init__` (72), `TablePage.__init__` (71), `StackSidebar.__init__` (69), `Graph._draw_plot()` (67), `amdgpu` `read_sample()` (62), `graph_hover` `draw()` (61) | Proposed: Feature B | Each was already over: heavy, by the standard's rule |
| Source clones: `set_plan()` / `_regroup()` in `core/history.py` and `gpu/intel_gpu_top/history.py`; the AMD and NVIDIA backends' and views' alike blocks; `intel_gpu_top/clients.py` and `ui/pages/table.py`'s column setup | Proposed: Feature C | A shared base across the core and the GPU backends: an interface change |
| `DeviceKind` and `PageKind` list the same kinds (`devices/base.py`, `ui/page.py`) | None | Pages add *Apps* and *Processes*; an enum can't extend another, and tying page kinds to device kinds would make the UI's list follow the devices' |
| 29 files and functions between 80% and 100% of their limit | None now | Under the limit; noted for the next audit |

## Options

| Option | For | Against |
|---|---|---|
| **A: Test modules split, UI test setup shared** | The largest findings by far (test modules up to twice the limit; 55 clones); faster to read and change tests | Many files touched at once; no user-visible change |
| **B: Oversized source modules and functions** | `graph.py` and `history_store.py` split, the long constructors and `_builders()` broken up: the code most often changed | Touches the UI's busiest code; must keep every test green step by step |
| **C: Shared code for the GPU backends and histories** | One `set_plan`/`_regroup`, shared view and backend helpers: a new GPU vendor gets them for free | Changes the GPU backend interface; best done with Feature 46 (display-free views) |

**Recommendation:** log A and B as Features now (A first: it makes B's
test changes smaller); fold C into Feature 46, which already reshapes
the views.

## Answer

2026-12-02: the user chose the recommendation: [Feature 78: Smaller test modules with shared UI test setup](../features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md) (A), [Feature 79: Oversized source modules and functions split](../features/feature-79-oversized-source-modules-and-functions-split.md) (B), and option C as step F46.5 of [Feature 46](../features/feature-46-display-free-views-shared-by-every-front-end.md).

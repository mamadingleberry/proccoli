# Feature 79: Oversized source modules and functions split

Design note: [design/features/feature-79-oversized-source-modules-and-functions-split.md](../../design/features/feature-79-oversized-source-modules-and-functions-split.md)

*Open.*

**Asked for (2026-12-02):** the refactoring audit's finding B ([Spike 12](../spikes/spike-12-refactoring-audit.md)); the user chose to log it.

**Goal:** The code changed most often gets easier to change: no source module over 600 lines and no function over 60. No change users see.

**Decided:** 2026-12-02: logged as its own Feature, after Feature 78. `graph.py`'s split should agree with Feature 46's `ChartModel`, so that part waits for, or goes with, Feature 46.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F79.1 | `PreferencesDialog._builders()` (116 lines) and the two long `__init__`s in `ui/dialogs/preferences.py` broken up | The Preferences tests unchanged |
| F79.2 | `build_context()` (80 lines) split into the services it builds | The context tests unchanged |
| F79.3 | The long constructors: `OverviewPage`, `TablePage`, `StackSidebar` | Their smoke tests unchanged |
| F79.4 | `core/history_store.py` (644 lines) split (reading and writing apart: see Feature 47) | The history tests unchanged |
| F79.5 | `ui/widgets/graph.py` (653), `_draw_plot()` (67), `graph_hover` `draw()` (61), with Feature 46 | The graph smoke tests unchanged |
| F79.6 | `amdgpu` `read_sample()` (62) | The AMD tests unchanged |
| F79.7 | Each step: `refactor_check.py --audit` shows the item under its limit | `make check` |

## Found while doing it

- *Default: nothing yet.*

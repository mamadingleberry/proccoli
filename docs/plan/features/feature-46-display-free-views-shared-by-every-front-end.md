# Feature 46: Display-free views shared by every front end

Design note: [design/features/feature-46-display-free-views-shared-by-every-front-end.md](../../design/features/feature-46-display-free-views-shared-by-every-front-end.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium to large. **Depends on:** Feature 45 (somewhere outside `ui/` to put them). **Helps:** Feature 16 (the Web GUI's tiles, charts and process list), `--watch`, the window.

**Why (what the survey found):**

- Much of the window's logic has no Gtk in it but sits under `ui/`: `axes.py` (ticks and grids), `time_range.py`, `summaries.py`, `columns.py` (table columns and sorting), `sidebar_groups.py`, `layout.py`. `packaging/split.py` puts all of `ui/` in `proccoli-gui`, so the `proccoli` install, where `--watch` and the Web GUI run, can't use any of it.
- The Web GUI's charts are to look like the window's (filled area, axes, the "not running" shading: Feature 16, step F16.4). Today the ticks, the shading spans and the time range are worked out in `ui/axes.py`, `ui/widgets/graph.py` and `core/history.py`, partly inside the drawing widget.
- `--watch` already repeats some of it (its own process table sort and its bars in `watch/state.py` and `watch/render.py`).

**Goal:** A display-free `views/` package in the `proccoli` install: chart models (the series for a time range, the ticks, the "not running" spans, the scale), table models (columns, sorting, filtering), summaries and grouping. The window draws them with Cairo, `--watch` with text, and the Web GUI gets them as JSON and draws them on `<canvas>`.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F46.1 | Move the Gtk-free modules from `ui/` to `views/` (`axes`, `time_range`, `summaries`, `columns`, `sidebar_groups`, `layout`'s arithmetic) | Their unit tests, moved; `tests/test_static.py`: `views/` imports no Gtk |
| F46.2 | `views/chart.py`: `ChartModel` (series, ticks, not-running spans, scale) built from `History` and a time range; `Graph` draws a `ChartModel` | Unit: the model for a fixture history; the graph smoke tests unchanged |
| F46.3 | `views/table.py`: the process table's columns, sort and filter, shared by the window's tables and `--watch`'s *Processes* tab | `--watch`'s and the window's sort tests on one model |
| F46.4 | A JSON form of `ChartModel` for the Web GUI (`/api/history`) | The same buckets and ticks as the window for one range |
| F46.5 | Added 2026-12-02 from [Spike 12](../spikes/spike-12-refactoring-audit.md): the code the GPU backends and histories repeat goes into shared code: `set_plan()` / `_regroup()` in `core/history.py` and `gpu/intel_gpu_top/history.py`; the alike blocks in the AMD and NVIDIA `backend.py` and `views.py`; the column setup shared by `intel_gpu_top/clients.py` and `ui/pages/table.py` (with F46.3) | `refactor_check.py --audit` finds none of these clones; the GPU tests unchanged |

**Risks and open points:**

- `Graph` mixes drawing and data (Feature 21's R5 split axes out already); pulling the model out of it is the bulk of the work.

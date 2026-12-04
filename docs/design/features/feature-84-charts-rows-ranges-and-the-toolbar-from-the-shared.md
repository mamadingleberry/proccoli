# Feature 84: Charts, rows, ranges and the toolbar from the shared library

Plan: [plan/features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md](../../plan/features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md)

*✅ Built (2026-12-04); in Unreleased.*

### Context

[Feature 83](feature-83-colors-styles-and-settings-from-the-shared-library.md) took the look and settings from `mamadingleberry-app`. The library also has the charts (`core.history`, `core.axes`, `ui.axes`, `ui.hover`, `ui.layout`, `ui.chart_settings`, and the chart widgets in `ui.widgets`), rows, ranges and order (`core.time_range`, `core.reorder`, `core.table_diff`, and their widgets), and the graph toolbar and pages built on demand (`core.lazy`, `core.toolbar_items`, `ui.widgets.graph_toolbar`). Proccoli keeps its own copies until they move.

How far each copy has drifted (lines that differ, Proccoli's against the library's): `double_graph_box` 2, `table_diff` 2, `legend_chart` 5, `legend` 6, `layout` 6, `hover` 7, `time_range` 7, `chart_grid` 9, `reorder` 10, `range_editor` 11, `reorderable` 13, `info_row` 15, `section` 16, `chart_card` 16, `history` 19, `graph_box` 26, `meter` 28, `graph_hover` 35, `chart_settings` 46, `lazy` 92, `graph_toolbar` 108, `axes` 128, `toolbar_items` 133, `graph` 259.

### Options

| Option | How | For | Against |
|---|---|---|---|
| 1 (recommended) | A few modules a piece, display-free and most alike first, `graph.py` and the toolbar last | each build checked alone; a difference shows up in the piece that has it | nine builds to check |
| 2 | A module a piece | the smallest pieces | 24 builds |
| 3 | All at once | one build | a change in a chart is hard to trace |

### Decision

Option 1, as Features 82 and 83 did (the user, for the migration, 2026-12-03).

### How each piece moved

- **`table_diff`, `reorder`, `time_range`:** the same code, now in the library's `core` (they never needed a display); only docstrings differ. The tables, the sidebar's ordering, the toolbar, the range editor and Preferences import them from there.
- **`history`:** the same code; the library adds `define_metric()`. `DETAIL_PREFIX`, the `detail/` start of a GPU Details reading's name, is Proccoli's own, so it moved to `core/history_store.py`, which records those readings; the GPU controller and the protocol's snapshots import it from there.
- **`hover`, `layout`, `axes`:** the same code. The library splits `axes` in two: the tick arithmetic in `core.axes` (a terminal chart can use it) and `AxisGutter`, `PaneAxes`, `SidebarAxes` in `ui.axes`, which also re-exports the arithmetic. Proccoli's display-free users import `core.axes`.
- **`chart_settings`:** the same, but the library's `bind()` also takes `span_s` (a fixed span that *Graph Time Range* doesn't change) and `metric` (a `core.metrics.Metric`, whose `bits` says whether network units apply). The pages, the sidebar, the GPU tabs and the vendor views import it from there; only Preferences and the toolbar's items still name the graph keys in Proccoli's views.
- **`info_row`, `double_graph_box`, `range_editor`, `reorderable`:** the same code but for their docstrings; the library's `InfoRow` also takes a `metric` (its title from the metric). The device pages, the dialogs, Preferences, the sidebar's menu and the graph toolbar import them from there.

- **`legend`, `legend_chart`:** the same code; the library's `LegendChart` also takes a `metric`. It's built on the library's `GraphBox`, so until F84.7 the per-CPU chart's card is the library's and its neighbors' are Proccoli's; they size alike, as nothing checks the class. The meter stays Proccoli's: the library's loses a color set before it's in a window ([Feature 90](feature-90-the-sidebar-meter-from-the-app-library.md)).
- **`graph`, `graph_hover`, `graph_box`:** the same behavior; the library moves the drawing helpers to `graph_paint` (re-exported by `graph`) and splits painting into smaller methods; `GraphPane` and `GraphBox` take a `metric`. From here every chart Proccoli draws is the library's widget.
- **`section`, `chart_card`, `chart_grid`:** the same code; the library's `ChartCard` also takes a `metric`, its type names start `Mamadingleberry`, and its grid caption's class is `chart-grid-caption`. Proccoli now installs the library's widget CSS (`ui.widgets.CSS`) instead of its own copy of it, so the caption keeps its padding.
- **`lazy`, `toolbar_items`, `graph_toolbar`:** the library has the general halves. Its `LazyPages` takes any page and an optional stub, so `ui/lazy.py` keeps only `StubPage` (a sidebar entry and Overview card from the monitor alone) and re-exports `LazyPages`. Its `toolbar_items` lists items in a `ToolbarItems`, with `CHART_ITEMS` (time range, axes, grid) and `places` where Proccoli had `page_kinds`; `ui/toolbar_items.py` keeps Proccoli's `ITEMS` (the chart items, then *Logical CPUs*, fixed, only where the page kind is `cpu`), `GRAPH_TIME_RANGES` for Preferences, `toolbar_shown()` and `PINNED_NOTE`. The window builds the library's `GraphToolbar` with those items and that note, so a control Lightweight Mode fixes still says "fixed by Lightweight Mode".

### Trade-offs

Proccoli's charts now change when the library's do: a change there needs Proccoli's screenshots compared. What stays Proccoli's: which readings each page charts, the sidebar's entries and their colors, the toolbar's own buttons.

**Project overview window:** nothing: this is a refactor with no new work-log data.

# Feature 84: Charts, rows, ranges and the toolbar from the shared library

Design note: [design/features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md](../../design/features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md)

*✅ Built (2026-12-04); in Unreleased.*

**Asked for (2026-12-03):** the migration's step M4 (the library's `docs/app_migrations/MIGRATION_PROCCOLI.md`), chosen as "Start M4: Feature 84". Done like M3 ([Feature 83](feature-83-colors-styles-and-settings-from-the-shared-library.md)): a piece at a time, with a build for the user to check after each.

**Goal:** Proccoli's charts and chart widgets, its rows, ranges and ordering, its graph toolbar and its pages built on demand come from the shared library, so fixes to them reach every app; every page looks and works as before.

**Decided:**
- 2026-12-03: a few modules a piece, display-free and most alike first, the graph widget and the toolbar last; a build for the user after each (the user, for the migration).
- 2026-12-03: CI's access to the library stays waiting (the user, in Feature 82).

## Steps

Each piece: Proccoli imports the modules from `mamadingleberry_app`, drops its own, keeps the tests the library doesn't have (pointed at the library's), then `make check`, the screenshots compared, `make deb` and the install commands.

| Step | Create / change | Test |
|---|---|---|
| F84.1 ✅ | `ui/table_diff.py`, `ui/reorder.py`, `ui/time_range.py` (the library's `core`) | their tests |
| F84.2 ✅ | `core/history.py` (the recorder's too) | its tests; the recorder's history as before |
| F84.3 ✅ | `ui/hover.py`, `ui/layout.py`, `ui/axes.py` (the library's tick arithmetic is in `core.axes`) | their tests |
| F84.4 ✅ | `ui/chart_settings.py` | its tests |
| F84.5 ✅ | `ui/widgets/info_row.py`, `double_graph_box.py`, `range_editor.py`, `reorderable.py` | their smoke tests; screenshots unchanged |
| F84.6 ✅ | `ui/widgets/legend.py`, `legend_chart.py` (`meter.py` moved to [Feature 90](feature-90-the-sidebar-meter-from-the-app-library.md)) | as above |
| F84.7 ✅ | `ui/widgets/graph.py`, `graph_hover.py`, `graph_box.py` | as above |
| F84.8 ✅ | `ui/widgets/section.py`, `chart_card.py`, `chart_grid.py` | as above |
| F84.9 ✅ | `ui/lazy.py`, `ui/toolbar_items.py` (their general halves), `ui/widgets/graph_toolbar.py` | as above |

**Found in F84.8 (2026-12-03):** the three are the same code but for names: the library's types are `MamadingleberrySectionGrid` and `MamadingleberryChartGrid` (nothing in Proccoli names a type), and its grid caption's class is `chart-grid-caption` (Proccoli's was `device-caption`), styled by the library's widget CSS. Proccoli's `ui/style.py` CSS was the library's `ui.widgets.CSS` rule for rule, plus `.legend-off` and `.graph-section`, which nothing used; so Proccoli now installs `ui.widgets.CSS` and keeps no CSS of its own. The library has no tests of `Section`, `ListSection` and `CardSection`, so `test_sections.SectionWidgetTest` stays in Proccoli for now, pointed at the library's.

**Found in F84.7 (2026-12-03):** the library's graph is Proccoli's split up: its drawing helpers (`graph_runs`, `snap_to_device`, the patterns, the colors) are in `graph_paint`, which `graph` re-exports, and `paint` is three methods; its hover draws the dots in a method of their own; `GraphPane` and `GraphBox` take a `metric`. Every graph and graph card test Proccoli had, `test_graph_helpers` whole, was the same test in the library, so they went; `test_ui_widgets` keeps the demo page's. The library's graph, meter and cards no longer sit beside Proccoli's own.

**Found in F84.6 (2026-12-03):** the library's `Meter` takes its entry color from the window's theme (`theme_of`), so a color set before the meter is in a window is lost (checked with a script: Proccoli's meter kept `entry-color-3`, the library's had none). The sidebar does set it before (`SidebarItem.meter`), but colors its entries again once they're in the window (`assign_colors`), so Proccoli's bars kept their colors in practice; the meter still shouldn't depend on that. The user had the library fixed (its Bug 12) and the meter moved in ([Feature 90](feature-90-the-sidebar-meter-from-the-app-library.md)). The library's `LegendChart` is built on the library's `GraphBox` while Proccoli's own `GraphBox` stays until F84.7; nothing in Proccoli checks a card's class, so the two live side by side, as `DoubleGraphBox` has since F84.5; one test's `get_ancestor(GraphBox)` now names the library's.

## Found while doing it

- F84.1: the library's `table_diff` and `reorder` tests are Proccoli's (`reorder`'s with mail folders for IDs), so `test_table_diff.py` and `test_reorder.py` went; `test_time_range.py` keeps the long-range axis labels and Lightweight Mode's cap. 19 tests fewer, 1570.
- F84.2: the library's `history` adds `define_metric()`; Proccoli's `DETAIL_PREFIX` (how the recorder names a GPU Details reading) moved to `core/history_store.py`. The library's 23 history tests are Proccoli's, so `test_history.py` went; `test_watch` now also checks `--watch` loads none of the library's history.
- F84.3: the same code in all three; the library's `ui.axes` re-exports `core.axes`' names. Display-free users (the Network and Bluetooth tops, hover's spans, summaries) import `core.axes`, the rest `ui.axes`. `test_hover`, `test_layout` and `test_chart_grid` are the library's; `test_axes` too, but for `test_span_follows_settings`, which tests `ChartSettings` and moved to `test_chart_settings.py`.
- F84.4: the library's adds `span_s` (a graph's fixed span, for one read back from a history file) and `metric` (whose `bits` replaces `rates_in_bits`) to `bind()`; Proccoli passes neither. Its tests use the library's in-memory settings; Proccoli keeps one test, the span on its own time range and update interval keys. `test_static`'s graph-keys check no longer allows a module of its own for the chart settings.
- F84.9: the library's `lazy` and `toolbar_items` are general (any page; an app's own `ToolbarItems`, `places` for `page_kinds`); Proccoli keeps `StubPage`, its items with *Logical CPUs*, `toolbar_shown()` and the Lightweight Mode note, and `graph_toolbar.py` went. The library tests `LazyPages`, listing, showing and hiding items, and the toolbar widget, so those copies went; Proccoli keeps its items against its schema, *Logical CPUs*, and the window and Lightweight Mode tests.
- F84.5: all four are the same code; the library's `InfoRow` also takes a `metric` for its title. The library tests the info row, the double graph box, the range editor and the reordering keys, so Proccoli's copies of those tests went; the Preferences and toolbar tests that use the range editor and reordering stay.

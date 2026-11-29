# Feature 33: A page's graphs sized as a group

Design note: [design/features/feature-33-pane-graphs-sized-as-a-group.md](../../design/features/feature-33-pane-graphs-sized-as-a-group.md)

*✅ Built; in v0.9.0.* Graphs on one page (for example the
Processor's usage, frequency and temperature) ended up different sizes.
They now form a group that shares one height and resizes together as the
window changes.

| Step | Create / change | Test |
|---|---|---|
| F33.1 | Pure `group_size(available, count, orientation) -> (w, h)` in `ui/layout.py`, keeping the "never taller than wide" rule *(superseded by F33.5: the page already knows its rows and widths, so the rule takes those)* | Unit, table-driven (portrait, landscape, 1–6 graphs) |
| F33.2 | A `GraphGroup` that lays its graphs out at that size (one `Gtk.SizeGroup` per group) *(superseded by F33.6)* | UI: three graphs, equal allocations at two window sizes |
| F33.3 | Device pages use `GraphGroup` *(superseded by F33.6)* | `shoot.py` scenes for each page |
| F33.4 | DESIGN §9.1 | — |
| F33.5 | `layout.group_height(viewport, fixed, row_widths, reserves, limits)`: one height for every graph; the narrowest row's cap holds for all; legends come out of the spare height, not their graph. Replaces `fit_heights` and `graph_in_area` | `GroupHeightTest` (shares, minimum, portrait cap, the narrowest row caps the group, legends) |
| F33.6 | `DevicePage.fit` sets that one height on every fitting graph | `test_a_pages_graphs_are_one_size` (Demo Device: 248 / 170 / 170 px before), `test_the_per_cpu_chart_is_the_size_of_the_others` (106 / 177 px before); both failed before the change |

**Found while doing it:**
- Two things made a page's graphs differ. A pair side by side (Read and
  Write) is half as wide, so the "never taller than half its width" cap
  held for it alone, and the graph above it was taller. And the per-CPU
  chart's legend was taken out of its graph's height (since v0.2.0, so
  the chart and legend took the total chart's area), which made it
  shorter than Frequency and Temperature.
- No `GraphGroup` widget or `Gtk.SizeGroup` was needed. `FittingPage`
  already refits on every size change, and a `SizeGroup` matches
  requested sizes, which graphs don't make: their heights are set.
- Width: a pair's graphs are half as wide as the others by design, and
  stack on portrait and narrow windows (`stack_pair`), as before. Only the
  height is shared.
- What changes for the Processor page: switching between the total and
  the per-CPU chart now grows or shrinks the card by the legend's height,
  instead of squeezing the per-CPU graph. The old test that pinned the
  shared area (`test_per_cpu_chart_and_legend_take_the_total_charts_area`)
  is replaced by `test_the_per_cpu_chart_is_the_size_of_the_others`.

**Cost:** 15.9 min; 24 model calls; 16,970 output tokens, 42,342 new input tokens, 5,822,455 cached input tokens re-read; ~$1.84 at API prices (much of the time was the headless UI runs).

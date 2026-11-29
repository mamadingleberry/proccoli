# Feature 57: No Data overlays wherever a graph has nothing to show

Design note: [design/features/feature-57-no-data-overlays.md](../../design/features/feature-57-no-data-overlays.md)

*✅ Built; in v0.9.0.*

**Asked for (2026-11-29):** "graphs must always show the `Proccoli
wasn't running (#)` as `No Data (from # - # <time unit>s ago)`. It must
show whenever there is no data to display for any portion of the graphs.
It should be configurable whether to display the No Data overlays or not."
Then: "the no data should be three options (Gray and light gray diagnol
stiped areas with no text (default), the current No Data displays, and
don't show no data sections)".

**Goal:** one overlay for every stretch of a graph with nothing to draw,
saying when it was, which the user can turn off.

**Decisions (made while building):**

- "No data" is any slot where no shown line has a value: before the
  history starts, while Proccoli wasn't running ([Feature 10](feature-10-shade-the-time-proccoli-wasn-t.md)),
  or where every reading is missing.
- Three styles (`no-data-style`, Preferences → Appearance → *Graphs* →
  *No Data*): **Striped**, the default: gray and light gray diagonal
  stripes, no text; **Labelled**: the dotted bar with the text on a pill
  when it fits (the whole text, else "No Data"; sidebar charts: none);
  **Hidden**: not marked.
- The hover heading says "No Data (from … ago)" when Striped or
  Labelled; Hidden marks nothing, the hover too.
- The unit follows the older end: seconds below 2 minutes, then minutes,
  hours, days ("from 5 - 2 minutes ago").

## Steps

| Step | Create / change | Test |
|---|---|---|
| F57.1 | `ui/hover.py`: `no_data_runs`, `run_at`, `run_span`, `ago_range`, `no_data_text` (replacing `offline_text`; `graph.offline_spans` removed) | `tests/test_hover.py`: `NoDataRunsTest`, `NoDataTextTest` |
| F57.2 | `Graph`: overlay over every run (`stripe_pattern`, or the dither with its label on a pill), `set_no_data_style`; the hover box over any run | `tests/test_ui_widgets.py`: striped by default, labelled is dithered, hidden marks nothing, before the history, missing readings, hover text |
| F57.3 | Setting `no-data-style` (enum `NoDataStyle`); `ChartSettings` applies it; Preferences combo | `tests/test_chart_settings.py`; the static settings checks |
| F57.4 | Docs, screenshots | `make check`; `offline-*` scenes |

**Cost:** 10.5 min in two stages (6.5 min, then 4 min for the three styles); 40 model calls; 34,551 output tokens, 61,480 new input tokens, 13,326,009 cached input tokens re-read; ~$3.84 at API prices.

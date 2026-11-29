# Feature 10: Shade the time Proccoli wasn't running

Plan: [plan/features/feature-10-shade-the-time-proccoli-wasn-t.md](../../plan/features/feature-10-shade-the-time-proccoli-wasn-t.md)

*Widened by [Feature 57](feature-57-no-data-overlays.md): the bar now
covers every stretch with no data, is labelled "No Data (from … ago)",
and can be turned off; `offline_spans` and `offline_text` became
`hover.no_data_runs`, `run_span` and `no_data_text`.*


*[PLAN.md, Feature 10](../../plan/features/feature-10-shade-the-time-proccoli-wasn-t.md). Done as v0.4.0; as built:* the parts of a graph
outside every recorded run get a dithered bar; a missing reading inside
a run stays a plain break.

```mermaid
flowchart LR
    DB["HistoryDb.sessions()<br/>(start, end) per run"] --> F["HistoryStore._fill<br/>offline_slots: slot outside every session"]
    F --> H["History.offline (bool per point)<br/>shared as Series.offline"]
    H --> G["Graph._draw_plot: tint → grid → offline_spans → lines"]
    P["dither_pattern(Theme.offline_rgba(), scale)<br/>2×2 checker, EXTEND_REPEAT, FILTER_NEAREST"] --> G
    H --> V["hover: offline_text<br/>'Proccoli wasn't running (2.5 h)'"]
```

- Live points are never offline; without the history database nothing
  is. Time before the first recording isn't drawn at all (a graph starts
  where its data does), and a suspend inside a run is a plain break.
- `offline_spans` places the bars with `graph_runs`' index-to-x mapping,
  half a point wider each side; their edges are rounded to device
  pixels, and the pattern has one pixel per device pixel at any scale.
- Every graph draws them, small ones included: they follow the same
  range.

# Feature 57: No Data overlays wherever a graph has nothing to show

Plan: [plan/features/feature-57-no-data-overlays.md](../../plan/features/feature-57-no-data-overlays.md)

*✅ Built; in v0.9.0.*

A graph's plot has `capacity` slots, newest at the right edge.
`hover.no_data_runs(values, capacity)` marks a slot empty when no shown
line has a value there, which covers the time before the history starts,
the time Proccoli wasn't running ([Feature 10](feature-10-shade-the-time-proccoli-wasn-t.md):
backfilled as missing values) and readings a device didn't report. Each
run is marked as `no-data-style` says (`hover.NoDataStyle`), over
`run_span` (half a slot wider each side, so it meets the lines):
**striped** (default): `stripe_pattern`, diagonal bands of gray and
light gray four device pixels wide, no text; **labelled**: the dither bar
with `no_data_text` centred on a pill when it fits, else "No Data";
**hidden**: nothing, and no runs at all. The hover box over a run says
"No Data (from … ago)" in the first two.

```mermaid
flowchart LR
    S["shown lines' values"] --> R["no_data_runs(values, capacity)"]
    R --> D{"no-data-style"}
    D -->|striped| T["gray diagonal stripes"]
    D -->|labelled| B["dither bar + label (PaneGraph)"]
    D -->|hidden| N[nothing drawn]
    R --> H["hover: run_at(slot) → 'No Data (from 30 - 15 seconds ago)'"]
```

### Context

Only the time Proccoli wasn't running was shaded; missing readings were a
plain break in the line, and the start of a fresh history was blank.

### Options

| Option | How | For | Against |
|---|---|---|---|
| Keep the offline flags, add a second shade for gaps | Two kinds of bar | Says why | Two looks for one meaning; the user asked for one |
| **One rule: no shown value** | Runs from the values themselves | One look, no flags needed, covers every case | Can't tell "not running" from "not reported" |

### Decision

One rule from the shown values, with the time in the label instead of
the cause. `Series.offline` stays in the history (the recorder's history
store still uses it); the graph no longer needs it.

### Trade-offs

- Hiding every line of a chart makes it all "No Data" (the legend brings
  the lines back when the last one is hidden).
- On a fresh start, charts are mostly overlay until the history fills,
  unless the recorder's history fills them first.

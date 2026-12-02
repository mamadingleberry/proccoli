# Feature 46: Display-free views shared by every front end

Plan: [plan/features/feature-46-display-free-views-shared-by-every-front-end.md](../../plan/features/feature-46-display-free-views-shared-by-every-front-end.md)

*Open: a proposed refactor, not built.*

Display-free view logic (ticks, time ranges, columns, summaries) sits under `ui/`, which only the window's install has. This moves it to a shared `views/` package that the window, `--watch` and the Web GUI all draw from.

```mermaid
flowchart LR
    H["History, readings"] --> V["views/: ChartModel, TableModel, summaries"]
    V -->|Cairo| G["window"]
    V -->|text| T["--watch"]
    V -->|JSON| W["Web GUI canvas"]
```

## Decision: view models outside `ui/`, in the `proccoli` install

**Status:** proposed (2026-11-29).

**Context:** Three front ends (window, terminal, browser) should show the same numbers, scales and gaps.

**Decision:** Move the Gtk-free modules to `views/`, add chart and table models, and have each front end only draw.

| Option | For | Against |
|---|---|---|
| **Shared view models** | One answer for ticks, gaps and sorting; the Web GUI matches the window | A move, and pulling the model out of `Graph` |
| Each front end works it out | Front ends stay independent | Three sets of ticks and gaps that drift apart |
| The server sends finished images | No chart code in JavaScript | No hover, no live updates; heavy on a small machine |

**Consequences:** `ui/` keeps only widgets. The Web GUI's chart module draws from a JSON `ChartModel` instead of recomputing it.

**Also (2026-12-02, [Spike 12](../spikes/spike-12-refactoring-audit.md)):** the GPU backends' repeated view, backend and history code moves into shared code here, since this Feature already reshapes the views; a new GPU vendor then gets it for free (step F46.5).

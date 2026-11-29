# Feature 33: Pane graphs sized as a group

Plan: [plan/features/feature-33-pane-graphs-sized-as-a-group.md](../../plan/features/feature-33-pane-graphs-sized-as-a-group.md)

*Built.* Every graph on a device page gets one height
(`ui/layout.py`'s `group_height`), shared out of the page's height and
capped by the narrowest graph's limits, so the page reads as one group
and its graphs resize together. Legends are added under their graph, not
taken from it. The details are in [§9.1](../09.1-widgets.md).

```mermaid
flowchart LR
    V["viewport height"] --> GH["group_height"]
    F["fixed: titles, info lines, margins"] --> GH
    R["each row's legend (reserve)"] --> GH
    W["narrowest graph's width → cap (½ × width, ≤ 560 px)"] --> GH
    GH -->|"one height, ≥ 120 px"| G1["Usage"] & G2["Read"] & G3["Write"]
```

**Decision:** one height for the page, the narrowest graph's cap for
all.

| Option | For | Against |
|---|---|---|
| Each row its own share and cap (before) | Full-width graphs use the height a pair can't | A page's graphs differ in size |
| **One height, the narrowest cap for all** | One look per page; resize together | A full-width graph above a pair is shorter than it could be; some height stays empty |
| Stack pairs whenever that makes the group taller | Bigger graphs | Pairs would stack on ordinary landscape windows |

**Trade-off:** on a page with a pair side by side, the space left below
the graphs grows; on a portrait or narrow window, pairs stack and the
cap is the full width's again.

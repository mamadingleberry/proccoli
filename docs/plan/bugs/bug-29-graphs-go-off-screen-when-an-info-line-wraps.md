# Bug 29: Graphs go off screen when an info line wraps

Design note: [design/bugs/bug-29-graphs-go-off-screen-when-an-info-line-wraps.md](../../design/bugs/bug-29-graphs-go-off-screen-when-an-info-line-wraps.md)

*Fixed in v0.9.0.*

**Seen:** found while explaining how a page's graphs are sized
([Feature 33](../features/feature-33-pane-graphs-sized-as-a-group.md)):
a page fits its graphs again only when its `fit_key()` changes, and that
key didn't include the graphs' titles and info lines. The user said:
"go ahead with the possible bug".

**Cause:** when a graph's info line wrapped to more lines as its reading
changed, the graphs below moved down but kept their height. On the
headless display the Memory page's last graph row ended 31 px below the
viewport (696 px against 665 px) until the window was resized.

## Steps

| Step | Do | Test |
|---|---|---|
| B29.1 | `DevicePage.fit_key` includes, for each graph, how much taller its row is than the graph (its title and info line) | `test_graphs_still_fit_when_an_info_line_wraps` failed before the fix (696 > 665) and passes after |

**Regression tests** (`tests/test_ui_pages.py`, `GraphsFillThePageTest`):
`test_graphs_still_fit_when_an_info_line_wraps`, and
`test_graphs_still_fit_when_a_graph_appears` (Swap shown again), which
passed before the fix too and guards the same rule.

**Cost:** 2.2 min; 11 model calls; 6,880 output tokens, 9,756 new input tokens, 946,671 cached input tokens re-read; ~$0.40 at API prices.

# Bug 41: A graphs-fit test fails at random on CI

Design note: [design/bugs/bug-41-a-graphs-fit-test-fails-at-random.md](../../design/bugs/bug-41-a-graphs-fit-test-fails-at-random.md)

*Fixed; in Unreleased.*

**Seen (2026-11-29):** CI failed on a docs-only commit: `test_graphs_still_fit_when_an_info_line_wraps` (`679.0 not less than or equal to 667`). With CI's DejaVu fonts it failed about half the time locally, also on the commits before Bugs 36–40.

**Cause (proven):** a test bug, not an app bug. After an info line wraps, the Memory page needs two frames to fit its graphs again: one lays out the taller row, then the fit sets the graphs' new height and the next frame applies it. The headless display draws about one frame a second once it's idle, so the graphs settle 1.7–1.9 s after the change, every time, at the right height (bottom 630 of 667). The test checked after a fixed 1.5 s.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B41.1 | The fit tests wait for the change to be laid out, then for the graphs to fit (at most 5 s each), instead of a fixed 1.5 s; the test for a graph appearing waits the same way | `GraphsFillThePageTest.test_graphs_still_fit_when_an_info_line_wraps`, `test_graphs_still_fit_when_a_graph_appears` (`tests/test_ui_pages.py`) |

**Proof:** red: 3 failures in 6 runs under DejaVu (4 in 6 on the commit before Bugs 36–40); green: 8 runs in 8 for both tests; the fixed 1.5 s wait put back, red again (3 in 6, `672.0 not less than or equal to 669`); restored, green.

**Cost:** 6 min; 19 model calls; 14,398 output tokens, 92,745 new input tokens, 2,334,636 cached input tokens re-read; ~$1.50 at API prices.

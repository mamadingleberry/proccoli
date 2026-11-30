# Bug 36: The Overview's grid breaks with wider fonts

Design note: [design/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md](../../design/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md)

*Open.*

**Seen (2026-11-29):** the first CI run on GitHub (Ubuntu 24.04, DejaVu Sans as the only Sans font) failed `test_tables_keep_their_room_below_the_grid` and `test_cramped_window_puts_the_tables_below_the_fold` (`tests/test_overview.py`): "the Overview never settled". Locally they pass; with `FONTCONFIG_FILE` limited to DejaVu they fail the same way.

**Cause (to confirm):** at 1024 × 768 without the sidebar the plan is 3 columns, 2 rows, but the cards' minimum width (286 px with DejaVu) is one pixel more than the cell the FlowBox gives them (285 px); the two-card *System* block then stacks its cards and the grid becomes three rows, so the fit never matches its plan. `plan_sections` checks the card width against the minimum before rounding to the FlowBox's whole pixels.

## Steps

To plan when it's fixed, with a regression test that fails first.

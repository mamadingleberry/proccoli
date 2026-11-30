# Bug 36: The Overview's grid breaks with wider fonts

Design note: [design/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md](../../design/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md)

*Fixed; in Unreleased.*

**Seen (2026-11-29):** the first CI run on GitHub (Ubuntu 24.04, DejaVu Sans as the only Sans font) failed `test_tables_keep_their_room_below_the_grid` and `test_cramped_window_puts_the_tables_below_the_fold` (`tests/test_overview.py`): "the Overview never settled". Locally they pass; with `FONTCONFIG_FILE` limited to DejaVu they fail the same way.

**Cause (proven):** the cards' text, not the rounding. A non-homogeneous FlowBox breaks lines by its children's *natural* widths, and an ellipsized label asks for its whole text there. With DejaVu, the Memory card's description ("4.4 GB / 16.0 GB · 16.0 GB DDR4 @ 2667 MT/s") is 297 px wide, so the card asks for 327 px; next to the 286 px Disk card and the 12 px gap that's 625 px, more than the *System* block's 620, so its two cards stacked and the grid became three rows. (The first guess, `plan_sections` rounding, was wrong.)

## Steps

| Step | Create / change | Test |
|---|---|---|
| B36.1 | `OverviewCard`: the title, description and facts labels ask for one character (`max_width_chars=1`); the grid sets the width | `CardFactsTest.test_long_text_doesnt_widen_a_card` (`tests/test_overview.py`); the two `GridFillsThePageTest` tests under DejaVu |

**Proof:** red `AssertionError: 280 != 870`; green; the fix reverted, red again with the same message; restored, green. All of `tests/test_overview.py` passes with `FONTCONFIG_FILE` limited to DejaVu.

**Cost:** Bugs 36–40 measured together: 10.1 min; 66 model calls; 42,284 output tokens, 153,509 new input tokens, 8,104,344 cached input tokens re-read; ~$3.69 at API prices.

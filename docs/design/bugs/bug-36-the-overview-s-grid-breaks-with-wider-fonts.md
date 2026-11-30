# Bug 36: The Overview's grid breaks with wider fonts

Plan: [plan/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md](../../plan/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md)

*Open.*

**Cause in the code (to confirm):** `plan_sections` (`ui/layout.py`) compares `section_card_width(...)` with `min_width` as a float, while the FlowBox floors each cell (and some by one more); `OverviewPage.plan_for` passes the cards' measured minimum as `min_width`.

**Fix (to design):** compare the floored cell width, less the FlowBox's extra pixel, with the minimum, so a plan never asks for a column its cards can't fill; a test in `tests/test_layout.py` with a minimum one pixel over the floored width, and the two Overview tests under DejaVu.

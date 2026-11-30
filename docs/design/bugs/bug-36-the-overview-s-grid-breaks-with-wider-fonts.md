# Bug 36: The Overview's grid breaks with wider fonts

Plan: [plan/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md](../../plan/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md)

*Fixed; in Unreleased.*

**Cause in the code:** `OverviewCard`'s ellipsized labels (title, description, facts) report their whole text as their natural width, and the section's non-homogeneous FlowBox breaks lines by natural widths, so one long description pushes a card onto its own line. (`plan_sections`' rounding, first suspected, is fine.)

**Fix:** the three labels get `max_width_chars=1`: they ask for one character and ellipsize in whatever width the grid gives the card. A card's natural width no longer depends on its text or the font.

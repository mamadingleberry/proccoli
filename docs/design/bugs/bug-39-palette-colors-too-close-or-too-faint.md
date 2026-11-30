# Bug 39: Some palette colors are too close or too faint

Plan: [plan/bugs/bug-39-palette-colors-too-close-or-too-faint.md](../../plan/bugs/bug-39-palette-colors-too-close-or-too-faint.md)

*Fixed; in Unreleased.*

**Cause in the code:** the palettes in the appearance code (see [09.3 Appearance](../09.3-appearance.md)) have no checks.

**Fix:** two tests in `tests/test_palette.py`: a color-blindness simulation (Machado et al. 2009, full severity, CIE76 ΔE ≥ 10 between any two colors, with System's blue accent first) for System and the five color-blind palettes, and 3:1 on the plot background for System. System's colors were searched for near their old hues; the published palettes are unchanged. The numbers are in [DESIGN_SYSTEM.md](../DESIGN_SYSTEM.md).

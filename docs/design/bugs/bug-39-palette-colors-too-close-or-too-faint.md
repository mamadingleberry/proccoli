# Bug 39: Some palette colors are too close or too faint

Plan: [plan/bugs/bug-39-palette-colors-too-close-or-too-faint.md](../../plan/bugs/bug-39-palette-colors-too-close-or-too-faint.md)

*Open.*

**Cause in the code:** the palettes in the appearance code (see [09.3 Appearance](../09.3-appearance.md)) have no checks.

**Fix (to design):** a display-free test that simulates the three color blindnesses and checks every palette's pairwise distance, and that every series color has at least 3:1 contrast on its style's background (the graph-line rule); then adjust the colors that fail, keeping the five color-blind palettes' published values.

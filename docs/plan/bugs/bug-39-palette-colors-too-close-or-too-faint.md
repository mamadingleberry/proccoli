# Bug 39: Some palette colors are too close or too faint

Design note: [design/bugs/bug-39-palette-colors-too-close-or-too-faint.md](../../design/bugs/bug-39-palette-colors-too-close-or-too-faint.md)

*Fixed; in Unreleased.*

**Seen (2026-11-29):** found while writing the system overview: the *System* palette's dark-style colors are hard to tell apart under protanopia and deuteranopia (ΔE about 4 for some pairs), and many series colors are under 3:1 contrast on light backgrounds. No test checks either.

**Cause:** palettes were chosen by eye; nothing measures them.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B39.1 | A display-free color-blindness simulation (Machado et al. 2009) in `tests/test_palette.py`: System (after a blue accent) and the five color-blind palettes keep every two colors ΔE 10 apart, with typical vision and the three color blindnesses | `PaletteDataTest.test_color_blind_palettes_stay_apart_for_color_blind_eyes` |
| B39.2 | Every System line 3:1 or more on its plot background (`#f3f3f3`, `#2c2c2c`) | `PaletteDataTest.test_system_lines_stand_out_on_their_surface` |
| B39.3 | New System colors in `core/palette.py`, each kept near its old hue; the five color-blind palettes unchanged (they already pass B39.1) | both tests above; `SeriesColorsTest.test_palette_without` |

**Proof:** red (ΔE 3.7 between `#d95926` and `#0ca30c` with deuteranopia; `#1baf7a` at 2.7:1); green; the old colors restored, red again; the new ones back, green.

**Left as they are:** the other palettes are published sets (Okabe–Ito, Paul Tol's, Viridis, Tableau, the editor and terminal themes); many of their colors are under 3:1 on a light background, and the color-blind tests don't ask the non-color-blind ones to stay apart. Changing them would break what their names promise, so they stay as published (the user's decision, 2026-11-29): System and the five color-blind palettes are the ones for accessibility.

**Cost:** Bugs 36–40 measured together: 10.1 min; 66 model calls; 42,284 output tokens, 153,509 new input tokens, 8,104,344 cached input tokens re-read; ~$3.69 at API prices.

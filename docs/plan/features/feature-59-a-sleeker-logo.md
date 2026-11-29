# Feature 59: A sleeker logo

Design note: [design/features/feature-59-a-sleeker-logo.md](../../design/features/feature-59-a-sleeker-logo.md)

*✅ Built; in v0.10.0.*

**Asked for (2026-11-29):** "create a sleeker logo (unless this was
recently completed in previous work) that uses the same concept from the
current one but uses a sleeker design and color set". The logo was last
changed in v0.5.0.

**Goal:** the same idea (a gauge whose needle is a broccoli, a sparkline
under it) in a flat, geometric style and a cleaner palette, still legible
at 16 px.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F59.1 | `packaging/make-logo.py` redrawn: slate face, one gradient scale lit to the reading, dot ticks, a smooth sparkline, a geometric broccoli; no random buds | `test_icon_is_the_generated_logo`, `test_logo_stays_inside_the_canvas` (`tests/test_packaging.py`); the no-planning-references check (the sparkline's path data is written inline, which it exempts) |
| F59.2 | `make icons`: the SVG and the PNGs, 16–512 px | `test_pngs_match_the_svg` |
| F59.3 | The screenshots that show it (About, the README's) | Looked at the About dialog; the 64, 32 and 16 px renderings |
| F59.4 | A scale and sparkline that stay apart from the broccoli with color blindness | `test_colors_stay_apart_with_color_blindness` (`tests/test_packaging.py`); the icon simulated for each type and looked at |

## Found while doing it

- Three drafts: the first crown's florets each had their own gradient
  and looked like bubbles; one gradient across the whole crown makes one
  silhouette. Bud dots looked like water drops and went; a single sheen
  stayed. The sparkline's filled area ended in a hard vertical edge, so
  it's a line with a dot at its newest point.
- **Too much green** (the user, after the first version): the scale went
  from green, lime, amber and coral to cool-to-hot (blue, violet, orange,
  red), and the sparkline from mint to light blue, so the broccoli is the
  only green.
- **Color blindness** (the user: "change the colors to consider color
  blindness"): simulated protanopia, deuteranopia and tritanopia (Machado
  et al. 2009) showed the blue-to-red scale's orange and red reading as the
  crown's olive (delta E 11), and blue against violet as one color (4.9).
  The scale is now periwinkle, lavender, cream and gold (delta E 21.8 or
  more from the crown for every type); `test_colors_stay_apart_with_color_blindness`
  failed on the old scale (11.3, protanopia) and passes on this one. The
  broccoli's colors are named constants (`CROWN`, `UNDERSIDE`, `STALK`) for
  the test.

**Cost:** three stages (the logo; the scale without green; colors for color blindness): 16 min; 39 model calls; 44,740 output tokens, 60,543 new input tokens, 30,729,276 cached input tokens re-read; ~$7.52 at API prices.

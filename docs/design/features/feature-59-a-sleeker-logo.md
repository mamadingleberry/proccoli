# Feature 59: A sleeker logo

Plan: [plan/features/feature-59-a-sleeker-logo.md](../../plan/features/feature-59-a-sleeker-logo.md)

*✅ Built; in v0.10.0.*

The design is in [9.3 Appearance](../09.3-appearance.md), *App icon*.

### Context

The first logo (v0.1.0, refined in v0.5.0) drew a textured broccoli
(seeded random buds over ten florets) on a gauge with three colored zones
and eleven ticks: detailed, and busy at small sizes.

### Options

| Option | For | Against |
|---|---|---|
| Keep the textured broccoli, change only the colors | Least change | Still busy; the texture turns to noise under 64 px |
| **Flat and geometric:** one-gradient scale, dot ticks, a crown of five circles in one gradient | Sleek, reads at 16 px, nothing random | Less "real" broccoli up close |
| A new concept | — | The gauge-and-broccoli idea is the name's joke; the user asked to keep it |

### Decision

Flat and geometric, same concept. Colors: a slate face (#232a3a to
#11151e); the scale cool to warm, periwinkle #7d9bff, lavender #b8b4ff,
cream #ffe1a0, gold #ffc23d; the sparkline periwinkle #9db0ff; the crown
#4fe08a to #16854a; the stalk #b8dc84 to #8cbf5a.

The broccoli is the only green (a first scale in green to coral was "too
much green", the user), and the scale is chosen for color blindness
("change the colors to consider color blindness", the user):

| Scale tried | Worst delta E against the crown (simulated) | Why not |
|---|---|---|
| Green, lime, amber, coral | — | Green beside green |
| Blue, violet, orange, red | 4.9 blue/violet (deuteranopia); 11.3 orange/crown (protanopia); 11.4 red/crown (deuteranopia); 15.3 blue/crown (tritanopia) | Red and orange read as the crown's olive for red-green color blindness |
| Okabe–Ito (sky blue, reddish purple, orange, vermilion) | 3.6 (protanopia) | The orange end, again |
| Blue to pink | stops 0.8–2.3 apart (protanopia, deuteranopia) | Collapses into one blue for red-green color blindness |
| **Periwinkle, lavender, cream, gold** | **21.8** (tritanopia); stops 16.8 or more apart | — |

Simulated with the Machado et al. (2009) matrices at full severity, CIE76
delta E; the test that keeps it is in `tests/test_packaging.py`.

### Trade-offs

The scale is lit only up to the reading, so its gold end shows only as a
faint track. Its warm end is gold, not red: red would sit against the
green broccoli for most color-blind people.

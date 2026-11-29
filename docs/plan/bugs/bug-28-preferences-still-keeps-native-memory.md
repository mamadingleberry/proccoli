# Bug 28: Preferences still keeps 1–3 MiB of native memory per open

Design note: [design/bugs/bug-28-preferences-still-keeps-native-memory.md](../../design/bugs/bug-28-preferences-still-keeps-native-memory.md)

*Fixed in v0.9.0.* Not a leak: memory levels off. What was fixed
is `tests/ui/dialog_memory.py`, whose average over 30 opens made a
filling cache look like a leak.

**Seen:** "there still appears to be a memory leak with the preferences
menu window", after [Bug 26](bug-26-about-1-mb-still-leaks-when-preferences-opens.md)'s fix.

**Measured (2026-11-28, real display):** `tests/ui/dialog_memory.py
preferences 30`. Every dialog, settings handler and Proccoli widget is
freed (handlers 100 → 100, dialogs 1 → 0, Proccoli widgets 185 → 182).
RSS still grows by 1.14 MiB per open, or 3.17 MiB with tracemalloc on.
In the traced run the Python heap stayed flat (5.1 → 5.2 MiB), and
`malloc_trim(0)` gave back only about 5 MiB of the growth.

**First guess (before the steps):** native memory kept below Proccoli, in GTK,
libadwaita or the GL renderer. It isn't Python objects and isn't memory
that glibc has freed but not returned. Bug 26 found the same pattern in
libadwaita 1.5's `Adw.AboutDialog`. Not yet known: which library, and
whether it levels off after enough opens.

## What the steps found (2026-11-29)

- **B28.1, a bare `Adw.PreferencesDialog`** (240 rows, no Proccoli code):
  +27.8 MiB per open, with every dialog freed in Python. The same rows in
  a plain `Gtk.Window`: +0.07 MiB. Removing the pages on close: +3.6 MiB.
  Disposing the dialog: no change. So libadwaita 1.5.0 (GTK 4.14.5) keeps
  a lot of a large preferences dialog; Proccoli's dialog is much smaller
  and isn't held that way.
- **B28.3, the renderers:** the bare probe grew the same on `cairo`,
  `gl`, `ngl` and `vulkan` (27.6–28.2 MiB per open), so it isn't GPU
  textures or glyph caches.
- **B28.2, 100 and 120 opens of Proccoli's Preferences:** memory levels
  off. 120 opens: 235 MiB after the first, then 264, 267, 268, 271, 271
  every 24 opens; +0.01 MiB per open over the last 24. The 30-open
  average (+1.14 MiB) was measured while caches were still filling.
- **Option A tried and undone:** one kept Preferences dialog, shown
  again, levelled off at the same place over 100 opens (277 MiB, against
  271 MiB for a new dialog each time), so it was taken out again.
- B28.4 (`heaptrack`) wasn't needed.

**The fix:** `tests/ui/dialog_memory.py` prints the memory along the way
and the rate over the last fifth of the run, and its usage says to use
100 opens or more. No change to Proccoli, and no change of toolkit (the
design note's Option C).

## Steps

| Step | Do | Proves |
|---|---|---|
| B28.1 | Open and close a bare `Adw.PreferencesDialog` with a few rows 30 times in a probe outside `src/`, with no Proccoli code | Whether libadwaita alone grows the same way |
| B28.2 | Run `dialog_memory.py preferences 100`, printing RSS every 10 opens | Whether the growth levels off (a cache) or keeps going (a leak) |
| B28.3 | Run the same with `GSK_RENDERER=cairo`, then `ngl` and `vulkan` | Whether the renderer's textures or glyph caches hold the memory |
| B28.4 | If it's still unclear: `heaptrack` on the 30-open run | Which C call sites hold the bytes still allocated at exit |
| B28.5 | Choose a fix from the design note's options *(no fix needed: not a leak)* | — |
| B28.6 | `dialog_memory.py` reports memory along the way and the last stretch's rate | 120 opens: +0.01 MiB per open over the last 24 |

**Regression check:** `python3 tests/ui/dialog_memory.py preferences 120`
on a real display: no handler, dialog or widget stays behind, and the
last stretch's rate stays near zero. The existing unit tests that a
closed Preferences dialog is freed are unchanged.

**Cost:** 18.7 min; 45 model calls; 35,250 output tokens, 135,902 new input tokens, 5,592,170 cached input tokens re-read; ~$2.91 at API prices (includes settling Feature 25's questions, done alongside).

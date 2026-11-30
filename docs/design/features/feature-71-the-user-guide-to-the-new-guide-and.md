# Feature 71: The user guide to the new guide and screenshot standards

Plan: [plan/features/feature-71-the-user-guide-to-the-new-guide-and.md](../../plan/features/feature-71-the-user-guide-to-the-new-guide-and.md)

*Open.*

### Context

The engineering skills now (their Feature 60) ask at the end of a
response to refresh the guide's screenshots when a UI file changed and
no screenshot did (`screenshots.ui_paths`), and set the user guide's
shape: an index (what it covers, the main screenshot, *What it shows*,
*The guide*) with a page per chapter in `docs/user-guide/`. This guide
is already in that shape; its `docs.user_guide` setting holds a note in
the path, and it has no `ui_paths` for its own UI. The skills' Feature
61 proposes dropping the light and dark pair of every scene (noise), and
keeping pairs only where the look is the subject.

### Questions for the user

1. **`screenshots.ui_paths`:** which files change what's seen? Proposed:
   `src/proccoli/ui/*`, `*.css`, `tests/ui/*` (the screenshot script).
   *Answered 2026-11-30: those three, as proposed.*
2. **Light and dark pairs:** keep a pair of every scene (today), or one
   style per scene, with pairs only in *Accessibility* and *Appearance*
   (recommended, and the skills' Feature 61, once decided there)?
   *Answered 2026-11-30 by [Feature 72](feature-72-one-light-picture-per-scene-pairs-only-for.md):
   one light picture per scene, a pair only in Appearance (not
   Accessibility).*
3. **The chapters' order:** keep this guide's order (it reads well for
   a system monitor), or follow the standard's (Getting started, using
   it, Preferences, Accessibility, Files and privacy, Troubleshooting)?
   *Answered 2026-11-30: the standard's order. *Lightweight Mode* and
   *In a terminal* move before *Preferences*, with the other "using it"
   chapters.*

### Decision

Settled with the user on 2026-11-30:

- `screenshots.ui_paths` names `src/proccoli/ui/*`, `*.css` and
  `tests/ui/*`: a change to any of them, with no screenshot changed,
  asks at the end of the response to refresh the pictures.
- The guide's chapters follow the standard's order: Getting started;
  using it (the window, devices, apps and processes, charts and history,
  Lightweight Mode, the terminal); Preferences; Accessibility; Files and
  privacy; Troubleshooting.
- One light picture per scene, a pair only in *Preferences › Appearance*
  (Feature 72, built).

### Trade-offs

- Dropping the pairs halves the screenshots to make and keep, and gives
  each picture the full width; readers of the dark style see light
  pictures outside *Appearance* (Feature 72).

# Feature 67: Every screenshot in light and dark, with color-blind palettes

Plan: [plan/features/feature-67-every-screenshot-in-light-and-dark.md](../../plan/features/feature-67-every-screenshot-in-light-and-dark.md)

*✅ Built; in v1.1.0.*

*Since [Feature 72](feature-72-one-light-picture-per-scene-pairs-only-for.md), each scene is shot light only, except the paired and app-listing scenes; the palettes below are unchanged.*

`DOC_SCENES` lists each documentation picture once; `doc_scene_variants()`
expands each to `<name>-light` and `<name>-dark` with
`{"palette": DOC_PALETTE, "color-scheme": light|dark}`, unless the scene
sets its own pair (`_light`, `_dark`: high contrast). Lightweight Mode
pins `color-scheme` and `palette` to the system's, so its dark pictures
set `Adw.StyleManager`'s scheme to dark, as a dark desktop would.
`shoot.py --doc-names` (with `terminal_shot.doc_names()`) is the list
`make screenshots` keeps, and `tests/test_meta.py` holds the README and
the guide to it: each picture beside its twin on one row, nothing kept
but unused, nothing stale.

### Decision

| Option | For | Against |
|---|---|---|
| **Both styles side by side** (chosen) | The reader sees both, as asked | Twice the pictures |
| `<picture>` with `prefers-color-scheme` | One picture at a time, matching the reader | Shows only one; not every viewer supports it |

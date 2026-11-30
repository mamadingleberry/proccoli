# Feature 72: One light picture per scene, pairs only for Appearance

Design note: [design/features/feature-72-one-light-picture-per-scene-pairs-only-for.md](../../design/features/feature-72-one-light-picture-per-scene-pairs-only-for.md)

*✅ Built; in Unreleased.*

**Asked for (2026-11-30):** "why do we still show light and dark mode screenshot examples for everything? didn't a skill update to say not to do this? check the skills and prompt me"

**Goal:** The README and the guide show one full-width picture per idea, not a light and a dark copy of each.

**Decided:** (the user, 2026-11-30) do it in Proccoli now rather than wait for the skills' Feature 61; light for single pictures; a pair only for *Preferences › Appearance*. This also answers Feature 71's second question.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F72.1 | `test_meta.py`: dark pictures only in pairs, only for the paired scenes; every kept picture used | test_pictures_are_light_with_pairs_only_where_chosen (red first) |
| F72.2 | `shoot.py` (`DOC_PAIRED`, `STORE_SCENES`) and `terminal_shot.py`: light only, except those | the same test |
| F72.3 | The README and the guide: single pictures, the pair kept in *Appearance*; stale dark pictures removed | the same test, test_docs.py |
| F72.4 | `proccoli-engineer`, Feature 71's note, DESIGN.md and PLAN.md | test_docs.py |

## Found while doing it

- The Full | Lightweight and Striped | Labelled tables compare two different things, so they stay as tables, with only their dark column dropped.
- The light pictures render the same as before, so `make screenshots` wasn't rerun; the 43 dark copies were removed by name.

**Cost:** 5.9 min; 31 model calls; 19,720 output tokens, 112,967 new input tokens, 3,880,565 cached input tokens re-read; ~$1.74 at API prices (measured from 2026-11-30T04:15:06Z; the earlier logging and the questions came before it).

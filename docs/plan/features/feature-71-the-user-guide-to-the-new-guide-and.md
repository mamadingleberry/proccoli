# Feature 71: The user guide to the new guide and screenshot standards

Design note: [design/features/feature-71-the-user-guide-to-the-new-guide-and.md](../../design/features/feature-71-the-user-guide-to-the-new-guide-and.md)

*Open.*

**Asked for (2026-11-30):** "log a feature requiring human input to [this project] to update per the new user guide standards" (the engineering skills' Feature 60, and their Feature 61 still to decide).

**Goal:** the user guide follows the engineering skills' new user-guide and screenshot standards, and a UI change asks to refresh its screenshots.

**Decided (2026-11-30):**

- The UI paths: `src/proccoli/ui/*`, `*.css` and `tests/ui/*`.
- The chapters in the standard's order: *Lightweight Mode* and *In a terminal* move before *Preferences*.
- One light picture per scene, a pair only in *Appearance*: built as Feature 72.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F71.1 | `docs/project-engineer.yml`: `screenshots.ui_paths` (`src/proccoli/ui/*`, `*.css`, `tests/ui/*`), `docs.user_guide_pages: docs/user-guide`, `docs.user_guide: docs/USER-GUIDE.md` | `project_config.py check` |
| F71.2 | The guide's pages: each starts with its way back, a *User guide ›* link to the index (already done) and the chapters follow the standard's order: Getting started, the window, devices, apps and processes, charts and history, Lightweight Mode, the terminal, Preferences, Accessibility, Files and privacy, Troubleshooting (`docs/USER-GUIDE.md`'s list and each page's place) | the docs test |
| F71.3 | *(Superseded by [Feature 72](feature-72-one-light-picture-per-scene-pairs-only-for.md).)* Screenshots: if the user takes one style per scene (the skills' Feature 61), shoot one style per scene, keep the pairs only where the look is the subject (*Accessibility*: palettes, contrast; *Preferences* → *Appearance*), and drop the *Light \| Dark* tables elsewhere | `check_screenshots.py` |

## Found while doing it

- *Default: nothing yet.*

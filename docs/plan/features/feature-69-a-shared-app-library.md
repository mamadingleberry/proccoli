# Feature 69: A shared app library: mamadingleberry-app

Design note: [design/features/feature-69-a-shared-app-library.md](../../design/features/feature-69-a-shared-app-library.md)

*Cancelled (2026-11-30): moved to the library itself, `mamadingleberry-app` (its Feature 1), at the user's request; kept here as history. Proccoli's side (the synced copy at `src/mamadingleberry_app/`) comes with that work.*

**Asked for (2026-11-30):** "Add a feature to abstract out all UI and
colors and logging standards and anything else that shouldn't be specific
to proccoli into ../mamadingleberry-app".

**Goal:** a library, `../mamadingleberry-app` (empty today), holding what
any of the maintainer's GNOME apps needs and Proccoli built for itself:
the look (styles, color-blind palettes, contrast, the hand cursor,
charts and sections), logging, settings and profiles, formatting, safe
text, the test and screenshot harness, and packaging. Proccoli then
imports it and keeps only what is about monitoring a computer. Each
piece moves with its tests and its standard, written down once.

## What moves, and what stays

| Part | Moves to the library (today in Proccoli) | Stays in Proccoli |
|---|---|---|
| **Colors and styles** | `core/palette.py`, `core/styles.py` (palettes, color-blind sets, tints, high contrast), `ui/theme.py`, `ui/style.py`, `ui/compat.py` | the entry colors' meaning (one per device) |
| **UI widgets** | `ui/widgets/graph.py`, `graph_hover.py`, `axes.py`, `legend.py`, `legend_chart.py`, `meter.py`, `section.py`, `chart_grid.py`, `chart_card.py`, `graph_box.py`, `double_graph_box.py`, `graph_toolbar.py`, `range_editor.py`, `reorderable.py`, `info_row.py`; `ui/layout.py`, `ui/hover.py` (No Data), `ui/cursor.py`, `ui/markup.py`, `ui/lazy.py`, `ui/time_range.py`, `ui/reorder.py`, `ui/table_diff.py` | pages, the sidebar's entries and groups, Preferences' layout, GPU views |
| **Dialogs** | the About builder (`ui/dialogs/about.py`, `ui/about_text.py`: details, release notes from metainfo, troubleshooting text), the shortcuts window | what Proccoli's About says |
| **Logging** | `core/applog.py` (UTC lines, levels, size cap, a second file), `core/runtime.py` (console logging), `core/watchdog.py` (stall reports) | which loggers exist |
| **Settings** | `core/settings.py` (GSettings wrapper, `for_tests`), `core/profile.py`'s pinning (`ProfileSettings`) | the schema, Lightweight Mode's choices |
| **Basics** | `core/units.py` (bytes, percent, durations, UTC), `core/textsafe.py`, `core/ticker.py`, `core/connections.py`, `core/jsonstream.py`, `core/sysroot.py`; `System`'s generic parts (programs, session bus, desktop apps, disks) | process control, the helper, GPUs |
| **History** (later phase) | `core/history.py`, `core/history_db.py`: a time series with minute and hour roll-ups, a size cap, UTC | which readings, the recorder |
| **Testing** | `tests/run_quiet.py`, `tests/run-headless.sh`, the screenshot harness (scenes, light and dark pairs, color-blind palettes, `terminal_shot.py`), fakes (`FakeStyleManager`, a `FakeSystem` base), the static checks (no planning references, OS calls only through seams, docs as indexes, platform floor) | Proccoli's scenes and fixtures |
| **Packaging** | `packaging/make-man.py` (man pages from argparse), the `.deb` and checksum steps of `build-deb.sh`, `make-logo`'s color-blindness check | Proccoli's packages, units and policy |
| **Standards** | written in the library's docs: UI (GNOME HIG, the hand cursor, sections), colors (palettes, contrast, never color alone), logging (UTC, levels, caps, no private data), screenshots (light and dark, color-blind palettes; the skills repository's waiting feature) | – |

## Decided with the user (2026-11-30)

1. **A copy in Proccoli's tree:** the library lives in
   `../mamadingleberry-app`; Proccoli carries a synced copy of its
   package at `src/mamadingleberry_app/`, so it still builds and installs
   from one checkout with no new package. A script copies a tagged
   version in and records which; a test checks the copy is unedited.
2. **Import name `mamadingleberry_app`**, in two halves:
   `mamadingleberry_app.core` (no display: Proccoli's recorder may import
   it) and `mamadingleberry_app.ui` (GTK 4 and libadwaita). `packaging/split.py`
   puts the first in `proccoli` and the second in `proccoli-gui`.
3. **License 0BSD**, as Proccoli.
4. **Standards: the rules as text in the skills repository, the code
   that applies them in the library**, after reloading the latest local
   skills (software-engineering 1.11.0: done; Proccoli's work log moved
   to its format). The library's docs point at the skills; its tests
   enforce what they say. The screenshot rules wait for the skills
   repository's *Screenshot standards* feature.
5. **The order:** as the steps below (not asked; the plan's own).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F69.1 | Set up `../mamadingleberry-app`: git, README, LICENSE (0BSD), SECURITY, CLAUDE.md, `docs/project-engineer.yml`, `mamadingleberry_app/core` and `ui`, its tests and quiet runner; in Proccoli, `packaging/sync-app-library.sh` and the unedited-copy test | its `make check`; Proccoli's |
| F69.2 | Move the basics (`units`, `textsafe`, `ticker`, `connections`, `jsonstream`, `sysroot`) and logging (`applog`, `runtime`, `watchdog`) with their tests; Proccoli imports them | both repositories' `make check` |
| F69.3 | Move colors and styles (`palette`, `styles`, `theme`, `style`, `compat`) and their color-blindness and contrast tests | both |
| F69.4 | Move settings and profiles (`settings`, `ProfileSettings`) | both |
| F69.5 | Move the widgets and layout, the About and shortcuts builders, `markup`, `cursor` | both; Proccoli's screenshots unchanged |
| F69.6 | Move the testing harness and static checks, parameterized by project; Proccoli keeps its scenes | both |
| F69.7 | Move the packaging helpers | `make deb` |
| F69.8 | Move the time-series history | both; Proccoli's history files read as before |
| F69.9 | The library's `docs/design/DESIGN_SYSTEM.md` (the shared tokens: palettes, styles, contrast and color-blindness checks), pointing at the skills' rules; Proccoli's own `DESIGN_SYSTEM.md` keeps only its entry colors and logo | `tests/test_docs.py` in both |

# Investigation 4: What's unfinished, and what the docs lack, before 1.0.0

Plan: [plan/investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md](../../plan/investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md)

*✅ Done.*

## Looked at

- The code after Features 61 and 62 (primary). Every menu was walked in a
  running demo window and each item's action resolved (reliable: the
  real menus, not their source).
- `README.md`, `docs/USER-GUIDE.md`, `SECURITY.md`, the 44 screenshot
  scenes in `tests/ui/shoot.py`, `proccoli --help` and `proccoli-gui
  --help`.

## Findings: unfinished features

| # | Finding | Where people meet it |
|---|---|---|
| U1 | **Export Statistics only exports the running session.** The saved history (a day of every reading, a month of minutes, hours beyond) can't be exported from the window. [Feature 7](../features/feature-07-export-any-part-of-the-history.md) has been designed for it since v0.3.0. | Main menu → *Export Statistics…*; Preferences → *Recording* |
| U2 | No other unfinished menu, button or setting: no stubs or placeholders in the code; all 204 menu items resolve (*Show the Sidebar* is hidden by design while the sidebar fits); every setting is used (`tests/test_static.py`). | — |
| U3 | Open Features 16 and 17 (the Web UI) and 43–53 (refactors) have nothing on screen yet; they don't block a 1.0.0. | — |

## Findings: the docs

| # | Gap | Why it matters |
|---|---|---|
| D1 | **`SECURITY.md` says 0.4.x is the supported version** (now 0.10.0). | People can't tell what gets fixes; wrong for a 1.0.0 |
| D2 | **No picture of how the parts fit**: the window (`proccoli-gui`), the recorder (`proccoli`, per person or for the machine), `--watch`, the history files, the root helper. The README and the guide are text only here; the diagram exists only for contributors (`DESIGN_UML.md`). | The two packages and the background recorder are what people ask about first |
| D3 | **The user guide has no images**; the README has six. Scenes exist but aren't used for: Preferences (6 pages), the AMD Details tab, Lightweight Mode, a collapsed sidebar group, narrow and portrait windows, the About dialog, page sections | A 600-line guide without one picture |
| D4 | **No screenshot of Apps or Processes is possible**: demo mode has no processes (it never reads the real system), so `make screenshots` can't show them | Two of the main pages, never shown |
| D5 | **`proccoli --watch` has no picture** (a terminal, not a GTK window) | The headless use case is hard to imagine |
| D6 | **Command-line options missing from the guide:** `--once`, `--system`, `--debug`, `--version` (`proccoli`); `--debug`, `--version` (`proccoli-gui`) | A 1.0.0 should document its interface; there's also no man page |
| D7 | **No privacy section**: what is recorded, where, for how long, and that nothing leaves the machine | People ask before installing a recorder that runs at boot |
| D8 | **No accessibility section**: color-blind palettes, keyboard use, high contrast, text size | Scattered through Preferences' text |
| D9 | **No support matrix**: what each GPU vendor gives (Intel, NVIDIA, AMD; with and without administrator rights) | Spread over several paragraphs |
| D10 | Small: the README's *What you can do* has no sections or No Data mention; no `CONTRIBUTING.md` | Minor |

## Options

| Fix | Cost | For 1.0.0? |
|---|---|---|
| U1: build Feature 7 (export a range of the saved history) | Medium | Recommended: it's the one visible feature that does less than it seems |
| D1: `SECURITY.md` for 1.0.x, and a test that it names the current major version | Small | **Yes** |
| D2: a Mermaid diagram "How Proccoli fits together" in the README (short) and the guide (labelled) | Small | **Yes** |
| D3: images in the guide: Preferences, AMD Details, Lightweight Mode, a collapsed group, About, sections | Small (the scenes exist) | **Yes** |
| D4: demo processes (made-up apps and processes, like the demo devices) and Apps/Processes scenes | Medium | Recommended |
| D5: render `--watch` into an image (its `render` is display-free: draw its text lines with Pango) | Small–medium | Recommended |
| D6: a *Command line* section in the guide (every option of both programs); a man page | Small (section); medium (man page) | Section **yes**; man page optional |
| D7–D9: *Privacy*, *Accessibility*, *Graphics support* sections in the guide | Small | **Yes** |
| D10: README touch-ups; `CONTRIBUTING.md` pointing at `docs/` and the skills | Small | Optional |

## Recommendation

For 1.0.0: D1, D2, D3, D6 (section), D7, D8, D9 and D10's README part
(all documentation, small); D4 and D5 so every main view has a picture;
and U1 (Feature 7), the one feature that does less than its menu item
suggests. Leave the Web UI (16, 17) and the refactors (43–53) for after.

## Answer

The user's choice (2026-11-29): the documentation fixes (D1–D3, D6–D9
and the README's part of D10), the picture of `--watch` (D5), Export
Statistics for the saved history (U1), man pages and `CONTRIBUTING.md`
(D6, D10); not demo processes (D4). Built as
[Feature 63](../features/feature-63-the-user-docs-for-1-0-0.md) (the docs),
[Feature 64](../features/feature-64-a-picture-of-proccoli-watch.md) (`--watch`),
[Feature 65](../features/feature-65-man-pages.md) (man pages, the
*Command line* section) and
[Feature 7](../features/feature-07-export-any-part-of-the-history.md)
(export). Buttons keep the arrow cursor; `LICENSE` names mamadingleberry.
While answering, the user reported [Bug 35](../bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md).

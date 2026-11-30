# Feature 67: Every screenshot in light and dark, with color-blind palettes

Design note: [design/features/feature-67-every-screenshot-in-light-and-dark.md](../../design/features/feature-67-every-screenshot-in-light-and-dark.md)

*✅ Built; in Unreleased.*

**Goal:** every picture in the README and the user guide is shown twice,
light and dark, with a color-blind-safe palette, and covers all of
Proccoli's functionality; `make screenshots` keeps exactly those.

**Asked for (2026-11-30):** "I want new screenshots and updates to any/all
necessary markdown docs. If new markdown user guide docs are necessary
because a file gets too long, do so so long as the documentation
grain-level makes sense. Always use light and dark mode screenshots to
showcase ALL functionality (always show both). Use color blind palettes
in all examples [...] I want focus on ALL functionality, including
high-level differences for lightweight mode."

## Steps

| Step | Create / change | Test |
|---|---|---|
| F67.1 | `tests/ui/shoot.py`: `DOC_SCENES` (45: the Overview, sidebar, groups, narrow and portrait windows, every device page, GPU tabs, Apps, Processes and their dialogs, toolbar, custom range, No Data styles, export, every Preferences page, Lightweight Mode, high contrast and palettes, shortcuts, About); `doc_scene_variants()` makes `-light` and `-dark` with `DOC_PALETTE` (Okabe–Ito); new dialog kinds (`app-info`, `process-info`, `process-options`, `shortcuts`); exact page IDs | `make screenshots`: every scene ok |
| F67.2 | Lightweight Mode pins the desktop's style: its dark pictures set the desktop's color scheme dark (`_desktop_dark`) and put it back | the pictures |
| F67.3 | `tests/ui/terminal_shot.py`: light and dark terminals, a Logs tab | `tests/test_terminal_shot.py` |
| F67.4 | `--doc-names`; `make screenshots` copies exactly those into `docs/screenshots/` | `test_every_picture_comes_in_light_and_dark` (`tests/test_meta.py`): pairs on one row, every kept picture shown, nothing stale |
| F67.5 | The metainfo's screenshots in pairs (`environment="gnome:dark"`) | `appstreamcli validate`; `test_the_metainfo_screenshots_are_the_readmes` |

## Found while doing it

- A safety check refused a wildcard `rm` in the Makefile, so the target
  only copies; the test reports stale pictures and they're removed by
  name.

**Cost:** Features 66–68, done together (with planning and moving Feature 69): 45.5 min; 138 model calls; 132,776 output tokens, 235,798 new input tokens, 64,042,684 cached input tokens re-read; ~$17.35 at API prices.

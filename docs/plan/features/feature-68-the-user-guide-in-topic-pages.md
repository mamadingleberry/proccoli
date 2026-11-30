# Feature 68: The user guide in topic pages, showing everything

Design note: [design/features/feature-68-the-user-guide-in-topic-pages.md](../../design/features/feature-68-the-user-guide-in-topic-pages.md)

*✅ Built; in Unreleased.*

**Goal:** the user guide split into topic pages at the grain a reader
looks for (one page per part of the window or task), every function
shown in light and dark, and Lightweight Mode's differences side by
side with the full window.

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
| F68.1 | `docs/USER-GUIDE.md` becomes the index (what each page shows, the eleven topic pages); `docs/user-guide/`: getting started, the window, devices, apps and processes, charts and history, preferences, Lightweight Mode, the terminal, accessibility, files and privacy, troubleshooting | `tests/test_docs.py` (each page reachable from the index); `test_user_guide_links_resolve` (every page) |
| F68.2 | *Lightweight Mode*: a Full / Lightweight table from the profile's settings, and four side-by-side rows (Overview, Processor, a GPU, Preferences) | the pictures |
| F68.3 | The README's pictures as light and dark pairs; its links to the topic pages | `tests/test_meta.py` |
| F68.4 | Tests that read the guide read every page (`read_guide`, `guide_files`) | `tests/test_man.py`, `tests/test_meta.py` |
| F68.5 | The project skill, `CLAUDE.md`, `CONTRIBUTING.md`: the guide's pages and the picture rule | – |

**Cost:** Features 66–68, done together (with planning and moving Feature 69): 45.5 min; 138 model calls; 132,776 output tokens, 235,798 new input tokens, 64,042,684 cached input tokens re-read; ~$17.35 at API prices.

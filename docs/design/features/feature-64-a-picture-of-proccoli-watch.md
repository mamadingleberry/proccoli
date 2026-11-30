# Feature 64: A picture of proccoli --watch

Plan: [plan/features/feature-64-a-picture-of-proccoli-watch.md](../../plan/features/feature-64-a-picture-of-proccoli-watch.md)

*✅ Built; in v1.0.0.*

`--watch` draws with curses, which a headless display can't capture. Its
screen is already arithmetic (`watch.render.render(state, width, height)`
gives `(text, style)` pieces per row), so `tests/ui/terminal_shot.py`
draws those pieces itself with Pango and cairo, one character cell per
column: the picture is exactly what the terminal prints, with no
terminal, display or recorder. The data are made up (`DEVICES`,
`READINGS`, `PROCESSES`), never this machine's.

### Decision

| Option | For | Against |
|---|---|---|
| **Draw `render()`'s lines** (chosen) | Exact; no terminal; part of `make screenshots` | Its own colors, not any real terminal's |
| Run it in a terminal emulator and capture the window | A real terminal | Needs a display, a terminal and a recorder; flaky |

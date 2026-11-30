# Feature 62: A hand cursor on everything clickable

Design note: [design/features/feature-62-a-hand-cursor-on-everything-clickable.md](../../design/features/feature-62-a-hand-cursor-on-everything-clickable.md)

*✅ Built; in v1.0.0.*

**Asked for (2026-11-29), toward 1.0.0:** "Update mouse hoverover behavior
whenever something is clickable. for example hovering over a GPU graph in
the GPU overview page should change my mouse to whatever it hand/mouse/
whatever icon it should change to".

## Steps

| Step | Create / change | Test |
|---|---|---|
| F62.1 | `ui/cursor.py`: `clickable(widget)`, the `pointer` cursor | `tests/test_ui_cursor.py` |
| F62.2 | The Overview's and group pages' cards (the GPU cards on a GPUs page included), the busiest tables' rows, legend chips, sidebar entries, the GPU page's *Detailed Statistics* row | `HandCursorTest`: each has the hand; a plain button keeps the arrow |

## Found while doing it

- Buttons keep GNOME's arrow: they look clickable already, and the HIG
  keeps the hand for things that don't. Apps' and Processes' rows select
  rather than open, so they keep the arrow too.

**Cost:** Features 61–62 and Investigation 4, done together: 13.9 min; 46 model calls; 39,155 output tokens, 75,654 new input tokens, 42,093,273 cached input tokens re-read; ~$9.81 at API prices (all three).

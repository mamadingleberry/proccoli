# Feature 64: A picture of proccoli --watch

Design note: [design/features/feature-64-a-picture-of-proccoli-watch.md](../../design/features/feature-64-a-picture-of-proccoli-watch.md)

*✅ Built; in v1.0.0.* Picked for 1.0.0 in [Investigation 4](../investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md) (D5).

**Goal:** the README and the user guide show what `proccoli --watch`
looks like, refreshed by `make screenshots` like every other picture.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F64.1 | `tests/ui/terminal_shot.py`: made-up devices, readings and processes in a `WatchState`; `render()`'s lines drawn with Pango as a dark terminal (styles as the terminal shows them: dim, bold, reverse, underline); scenes `watch-overview`, `watch-processes` | `tests/test_terminal_shot.py`: the scene is the watch screen; the PNG is drawn whole |
| F64.2 | `shoot.py` shoots them too; `make screenshots` keeps `watch-overview` | – |
| F64.3 | The picture in the README (*Watch from a terminal*) and the guide's *In a terminal* | `tests/test_meta.py` (under 200 KB) |

## Found while doing it

- Subpixel antialiasing gave the box-drawing characters colored fringes:
  the layout uses gray antialiasing.

**Cost:** 1.9 min; 16 model calls; 11,366 output tokens, 20,086 new input tokens, 3,750,506 cached input tokens re-read; ~$1.14 at API prices.

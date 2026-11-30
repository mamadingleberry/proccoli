# Feature 65: Man pages

Plan: [plan/features/feature-65-man-pages.md](../../plan/features/feature-65-man-pages.md)

*✅ Built; in v1.0.0.*

The options live once, in each program's `build_parser()`. `--help`,
the man pages (`packaging/make-man.py`, committed in `data/man/` like the
icons) and the user guide's *Command line* section all follow them:
`tests/test_man.py` fails when a page is stale or the guide misses an
option. Each page goes with its program (`install.sh`: the recorder's
with `--metrics`, the window's with `--gui`), so each `.deb` has its own.

### Decision

| Option | For | Against |
|---|---|---|
| **Generate from argparse, commit the output** (chosen) | One source; no build step at install; a test catches drift | A `make man` after changing an option |
| `help2man` at build time | Standard | A build dependency; its output follows `--help`'s layout, not a man page's |
| Write the pages by hand | Full control | Drifts from the options |

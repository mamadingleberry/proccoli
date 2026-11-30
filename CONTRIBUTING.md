# Contributing to Proccoli

Thanks for helping. Proccoli is a GTK 4 / libadwaita system monitor in
Python, with no build step: system packages only.

## Getting started

```sh
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1
make run        # the window, from the checkout
make demo       # a made-up computer: every page, nothing read from your machine
make test       # the tests that need no display: one line when all pass
make check      # every test, on a private headless display
```

Run `make check` before sending a change; it must pass. Visual changes
also get `make screenshots` (the scenes land in `tests/ui/out/`). The
documentation's pictures come in pairs, light and dark, with a palette
made for color blindness; a new feature gets its scene in
`tests/ui/shoot.py` and its pair in the user guide.

## Where things are

- **[docs/DESIGN.md](docs/DESIGN.md)**: how Proccoli is built, an index of
  `docs/design/`. Start with the architecture overview and
  `DESIGN_UML.md`.
- **[docs/PLAN.md](docs/PLAN.md)**: the current state, open bugs and
  features, and the releases, an index of `docs/plan/`.
- **[docs/USER-GUIDE.md](docs/USER-GUIDE.md)** and the README are for
  users only.

## The rules the tests check

- **Reach the operating system only through the seams:** `/proc` and
  `/sys` through `SysRoot`, everything else (processes, D-Bus, programs,
  disks) through `System`, so tests can use fakes. Services are made in
  `context.build_context()` and passed in.
- **Keep logic out of widgets:** decisions and arithmetic go in modules
  that need no display, and get unit tests; widgets get a smoke test.
- **The recorder never imports the window's code** (`packaging/split.py`
  says which package each file is in).
- **The platform floor is Ubuntu 24.04:** GTK 4.14, libadwaita 1.5,
  Python 3.10. Newer APIs need a check and a fallback.
- **No planning references in code:** no feature, bug or release numbers
  in code, comments or tests. Say what the code does; the history goes
  in `docs/`.
- **American spelling:** "color", "behavior".

`tests/test_static.py` and `tests/test_docs.py` enforce most of these.

## Features, bugs and releases

Each feature and bug has a plan file and a design note under `docs/`,
linked from the two indexes, and a row in `docs/work-log.csv`. A bug fix
comes with a test that fails without it.

## Working with Claude Code

Proccoli is developed with [Claude Code](https://claude.com/claude-code).
`CLAUDE.md` and `.claude/skills/proccoli-engineer/` hold the rules above
for it, with the `software-engineering` and `engineering-skills` plugins
(`CLAUDE.md` says how to install them). You don't need Claude Code to
contribute.

## Reporting problems

Bugs and ideas: [open an issue](https://github.com/mamadingleberry/proccoli/issues).
Security problems: privately, as [SECURITY.md](SECURITY.md) says.

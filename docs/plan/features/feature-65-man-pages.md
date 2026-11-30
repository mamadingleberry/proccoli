# Feature 65: Man pages

Design note: [design/features/feature-65-man-pages.md](../../design/features/feature-65-man-pages.md)

*✅ Built; in v1.0.0.* Picked for 1.0.0 in [Investigation 4](../investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md) (D6).

**Goal:** `man proccoli` and `man proccoli-gui` work once installed, and
can't drift from the programs' real options; the user guide lists every
option too.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F65.1 | `build_parser()` in `metrics.py` and `app.py` (`parse_args` uses it) | the existing argument tests |
| F65.2 | `packaging/make-man.py`: NAME, SYNOPSIS, DESCRIPTION, OPTIONS (from the parsers' help), FILES, SEE ALSO; no version or date, so the pages change only with the options; `make man` writes `data/man/*.1` | `tests/test_man.py`: the pages are current; every option is in its page; roff escaping |
| F65.3 | `install.sh` installs `proccoli.1` with the recorder and `proccoli-gui.1` with the window, and removes them | `test_installed_with_their_programs` |
| F65.4 | The guide's *Command line* section: every option of both programs | `test_every_option_is_in_the_user_guide` |

## Found while doing it

- The guide said `proccoli --lightweight`; that's the window's option
  (`proccoli-gui --lightweight`). Fixed.

**Cost:** 2.4 min; 18 model calls; 13,792 output tokens, 25,854 new input tokens, 4,655,464 cached input tokens re-read; ~$1.34 at API prices.

# Bug 24: Memory grows each time Preferences opens

Design note: [design/bugs/bug-24-memory-grows-each-time-preferences-opens.md](../../design/bugs/bug-24-memory-grows-each-time-preferences-opens.md)

*Fixed in v0.7.0*; confirmed on a real display (30 opens: no dialog or handler left). What it missed, the dialog's parts, is [Bug 26](bug-26-about-1-mb-still-leaks-when-preferences-opens.md).

**Seen:** "There still appears to be a memory leak with some of the
Preferences menus" (Requires Human Input), then "it appears to leak
memory whenever the dialog window pops up".

**Found so far (2026-11-28):**
- Opening one Preferences dialog costs about 62 settings handlers and
  ~9–13 MiB (every page, row and swatch is built at once).
- Stacked dialogs ([Bug 23](bug-23-preferences-and-other-dialogs-stack.md))
  multiplied that with every press; fixed.
- When a dialog's `closed` signal fires, every settings handler is let
  go (`OneDialogEachTest`). Whether the dialog's widgets and memory are
  then freed couldn't be measured: on the headless display (Broadway with
  no browser attached) no `Adw.Dialog` ever finishes closing, not even an
  empty one, so `closed` never fires there; no virtual X or Wayland
  server is installed.

**Found next (2026-11-28):** after `closed`, every Python-side holder of
the dialog was traced: the only one left is the dialog's own
`RangeEditor` (a child widget holding the dialog's callback), a cycle
inside the dialog that Python's collector frees. Nothing long-lived (the
settings, the window, the app, the sidebar, the theme) holds a closed
dialog, so once libadwaita drops it after a real close, it can be freed.
What remains is to see that happen: `tests/ui/dialog_memory.py` opens and
closes a dialog N times in a real window (demo devices, in-memory
settings), waits for each real close, and reports handlers, live dialogs
and memory per open; on the headless display it says it can't close
dialogs rather than report a false leak.

    python3 tests/ui/dialog_memory.py preferences 30

**Next:** run the probe (open and close Preferences 30 times, then count
live dialogs, settings handlers and memory) once on a real desktop. If
memory still climbs after real closes: find what keeps a closed dialog
(its swatch factories, the sidebar's entry pages, GPU rows) and drop it
on `closed`; consider building pages on first visit instead of all at
once.

| Step | Create / change | Test |
|---|---|---|
| B24.1 | `tests/ui/dialog_memory.py` (kept, like `perf.py`); the holders traced after `closed` | Run on a real display: counts after 30 real opens and closes |
| B24.2 | Depending on B24.1: release what a closed dialog keeps; pages built on first visit | A test that a closed dialog is collected (where the display allows) |

**Cost so far** (the trace and the tool): 1.8 min; 6 model calls; 7,562 output tokens, 8,835 new input tokens, 4,296,155 cached input tokens re-read.

**Measured on the user's desktop (2026-11-28):** 30 opens and closes:
settings handlers 97 → 97, live dialogs 1 → 31, memory 287 → 558 MiB
(+9.02 MiB per open). A real leak: every closed dialog stayed alive.

**Cause:** the dialog's rows, list factories and swatches handed GTK
about 25 callbacks (signal handlers, drawing functions, the range
editor's `on_change`, its own `closed` handler, the app's `forget`) that
refer back to the dialog. GTK keeps them on its C side, where Python's
collector can't see them, so after libadwaita let go of a closed dialog,
it and its callbacks kept each other alive. The earlier trace looked only
for Python-side holders, so it found none.

**Fix:** every handler the dialog connects goes through its
`Connections` (`self.connections.connect(widget, …)`); drawing functions
through `_draws`, so `_let_go()` takes them back on `closed`; the range
editor's callback is cleared; the dialog's own `closed` handler and the
app's `forget` handler disconnect themselves. `EntryPage` creates its
`Connections` first, since its rows now use it.

| Step | Done | Test |
|---|---|---|
| B24.2 | The above, in `preferences*.py` and `app.py` | `test_a_closed_preferences_dialog_is_freed`: a closed, dropped dialog is collected (before the fix the same check kept it alive); the Preferences tests unchanged |

**Cost** (the desktop result to the fix): 5.4 min; 13 model calls; 14,283 output tokens, 771,478 new input tokens, 9,422,094 cached input tokens re-read.

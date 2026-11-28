# Bug 26: About 1 MB still leaks when Preferences opens

Design note: [design/bugs/bug-26-about-1-mb-still-leaks-when-preferences-opens.md](../../design/bugs/bug-26-about-1-mb-still-leaks-when-preferences-opens.md)

*Fixed in v0.8.0.*

**Seen:** "There still appears to be an approximately 1 MB memory leak
due to the Preferences window", then "fix the memory leak, ensure nothing
leaks from the Preferences menu".

**Measured** with `tests/ui/dialog_memory.py` on this machine's Wayland
desktop (demo devices, in-memory settings), 30 opens and closes. The
probe now also opens and leaves each sidebar entry's page twice per open,
and counts the widgets of Proccoli's own classes still alive.

| Probe | Before | After |
|---|---|---|
| Preferences, no entry pages | handlers 99 → 99, +1.1 MiB an open; one `RangeEditor` left per open | the same RSS; no widget left |
| Preferences, entry pages visited | handlers 147 → 1587, +4.5 MiB an open, 186 `EntryPage`s left | handlers 99 → 99, no widget left |
| Preferences, 150 opens | — | +35 MiB over the first 30 opens, then +6 MiB over the next 120 (caches filling, not a leak) |
| About | +2.3 MiB an open, steady over 150 opens (210 → 505 MiB) | +0.26 MiB an open |
| Shortcuts | +0.02 MiB an open | unchanged |

**Causes:**
1. **Entry pages:** opening a sidebar entry's page (Preferences →
   Sidebar → an entry) built a new `EntryPage` each time. The page before
   it was neither shut down nor dropped. Its 8 settings handlers kept it,
   and its rows, alive as long as the app ran, even after Preferences
   closed: only the last page per entry was shut down.
2. **The custom time range editor** (Preferences' *Custom Time Range*
   row and the toolbar's *Custom…* dialog): its two signal handlers refer
   back to the editor from GTK's side, where Python's collector can't see
   them. Bug 24 only cleared its `on_change`, so one editor stayed per
   open. In the toolbar, the whole *Custom…* alert stayed alive too.
3. **About:** libadwaita 1.5 keeps about 1.7 MiB of every
   `Adw.AboutDialog` it builds, even after the dialog is finalized. A bare
   libadwaita script with no Proccoli code shows it: 40 built, 40
   finalized, +1.72 MiB each. The same dialog shown again costs +0.17 MiB,
   which is what an empty `Adw.Dialog` costs.

| Step | Create / change | Test |
|---|---|---|
| B26.1 | `PreferencesDialog.open_entry` shuts down and drops the pages opened before; `_on_closed` uses the same `_let_go_of_entry_pages` | `test_opening_an_entry_again_lets_the_last_page_go`, `test_a_closed_dialog_with_entry_pages_is_freed` (both failed before the fix) |
| B26.2 | `RangeEditor.release()` (its handlers through `Connections`); Preferences calls it on `closed`, the toolbar's *Custom…* on its answer, which also disconnects its own `response` handler | `test_a_closed_preferences_dialog_is_freed` now checks the editor; `test_an_answered_custom_range_dialog_is_freed` (both failed before) |
| B26.3 | `Application.show_about` builds About once and shows the same dialog again | `test_about_is_built_once_and_shown_again` (failed before) |
| B26.4 | `tests/ui/dialog_memory.py`: walks every entry page, counts Proccoli's own live widgets, and calls one left per open a leak | Run on the desktop: the table above |

**Found while doing it:**
- The probe's first run on this desktop said the display "never finished
  closing a dialog"; every run after that worked. The first open (which
  fills caches) probably took longer than the 5 s it waits.
- What's left in Preferences (+0.05 MiB an open after the first 30)
  isn't Python's: no dialog, handler or Proccoli widget stays.
  Building Preferences once and keeping it would avoid even that, but
  would hold all of its rows and handlers while the app runs.

**Cost:** 19.7 min; 52 model calls; 30,276 output tokens, 69,865 new input tokens, 5,592,024 cached input tokens re-read; ~$2.28 at API prices (much of the time was the desktop probes, 30–150 opens each).

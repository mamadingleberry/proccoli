# Feature 31: Preferences' Sidebar Style lists every mode

Design note: [design/features/feature-31-sidebar-style-in-preferences-lists-every-mode.md](../../design/features/feature-31-sidebar-style-in-preferences-lists-every-mode.md)

*✅ Built; in v0.7.0.* Preferences' *Sidebar Style* offers only
*Full* and *Icons Only*; the main menu offers *Full*, *Icons Only* and
*Hidden*. Both show the same list, from `sidebar_style.menu_modes()`,
and both set the mode through `sidebar_style.choose()`.

| Step | Create / change | Test |
|---|---|---|
| F31.1 | Preferences' row built from `menu_modes(full_allowed)`; picking one calls `choose()` and writes both settings | Unit: the row's options equal the menu's, in and out of Lightweight Mode |
| F31.2 | The row follows changes made from the menu or F9 | UI: toggle F9, the row shows *Hidden* |
| F31.3 | README (*Preferences*) | — |

**Done:**

| Step | Done | Test |
|---|---|---|
| F31.1 | `PreferencesDialog._sidebar_mode_row`: the options are `menu_modes(full_allowed)` with the menu's labels; picking one calls `choose()` and writes `sidebar-shown` (and `sidebar-style` unless Lightweight Mode fixes it) | `test_style_lists_every_mode_the_main_menu_has`; `test_sidebar_style_leaves_out_full_but_still_hides` (Lightweight: *Icons Only*, *Hidden*, the row not greyed out) |
| F31.2 | The row follows `sidebar-shown` and `sidebar-style`, so F9 and the main menu move it | `test_hidden_keeps_the_style_and_follows_f9` |
| F31.3 | User guide (*Preferences → Sidebar*), §9.5 | – |

**Found while doing it:** in Lightweight Mode the old row was greyed out
with a padlock, since its key is fixed; it now stays usable (only *Full*
is left out, as in the menu), so a row can say it handles its own pin
(`handles_pin`).

**Cost:** 2.5 min; 6 model calls; 7,016 output tokens, 9,443 new input tokens, 4,498,936 cached input tokens re-read.

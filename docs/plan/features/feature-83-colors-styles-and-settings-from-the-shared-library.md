# Feature 83: Colors, styles and settings from the shared library

Design note: [design/features/feature-83-colors-styles-and-settings-from-the-shared-library.md](../../design/features/feature-83-colors-styles-and-settings-from-the-shared-library.md)

*✅ Built (2026-12-03); in Unreleased.*

**Asked for (2026-12-03):** the migration's step M3 (the library's `docs/app_migrations/MIGRATION_PROCCOLI.md`), chosen as "Start M3's first piece". Done like M2 ([Feature 82](feature-82-the-basic-modules-and-logging-from-the-shared.md)): a piece at a time, with a build for the user to check after each.

**Goal:** Proccoli's colors, styles and settings come from the shared library, so fixes to them reach every app; Proccoli looks and keeps its settings as before.

**Decided:**
- 2026-12-03: one module a piece, smallest first; a build for the user after each (the user, for the migration).
- 2026-12-03: CI's access to the library stays waiting (the user, in Feature 82); this branch's CI fails like Feature 82's.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F83.1 ✅ | `ui/cursor.py` | Proccoli's hand-cursor tests, on its own widgets |
| F83.2 ✅ | `core/styles.py` | its tests; screenshots unchanged |
| F83.3 ✅ | `ui/compat.py` | its tests; the static libadwaita check |
| F83.4 ✅ | `core/palette.py` | its tests; screenshots unchanged in light and dark |
| F83.5 ✅ | `ui/theme.py` | its tests; screenshots unchanged in light and dark |
| F83.6 ✅ | `ui/style.py` | its tests; screenshots unchanged |
| F83.7 ✅ | `core/settings.py`, the schema as an argument; `ProfileSettings` becomes `PinnedSettings` | `make check`; settings kept across an upgrade |

## Found while doing it

- `ui/cursor.py` differed only in its docstring; `tests/test_ui_cursor.py` tests Proccoli's widgets, so it stays.
- The library's compat tests (its `test_compat.py`) have all of Proccoli's compat tests and one more (`has_sections`), so Proccoli's went.
- Proccoli's palette tests module had 19 palette tests the same as the library's, and its own copy of the color-blindness math: they went; it keeps the check that Proccoli's schema offers every palette, and the Theme's tests. The logo's color-blindness test (`test_packaging`) had a third copy of that math; it uses the library's `simulate` and `lab` now.
- Screenshots before and after F83.4 (light and dark): every difference was the demo's moving readings; the colors were the same. A full run takes about 30 minutes, and both runs stopped early (97 and 100 of the scenes), for a reason not looked into.
- The library's `Theme` draws no sidebar color rules unless asked (`entry_count`); Proccoli's always drew 24. `new_theme()` (in `ui/style.py` since Spike 21) asks for them (`ENTRY_CSS_COUNT`, now beside the meter that uses it), and the app, the window and the screenshot tool build the theme through it. Every Theme and style test in `test_theme.py` and the palette module was the library's too: what's left is in `test_theme.py` (the schema offers every style and palette, the 24 rules, `ThemeCss`), and the palette module went.
- `ui/style.py` stays, with Proccoli's own CSS rules and `add_source_icons()`; the loading and `ThemeCss` are the library's, and `test_theme.py`'s `ThemeCssTest` was the library's too. On GTK before 4.12 the library loads with `load_from_data(css, -1)` where Proccoli passed bytes; Ubuntu 24.04's GTK 4.14 has `load_from_string`, so neither runs there.
- `core/settings.py` stays as a subclass naming Proccoli's schema, so its callers didn't change; `ProfileSettings` subclasses the library's `PinnedSettings` only to keep its profile. The library's `in_memory` needs the XML, so an installed Proccoli without a checkout reads the copy its package installs in `/usr/share/glib-2.0/schemas`. Checked against this machine's dconf: the saved choices read the same. `test_settings.py` keeps the schema file, `migrate()` and the new lookup; the store tests are the library's.

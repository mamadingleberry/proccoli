# Feature 83: Colors, styles and settings from the shared library

Plan: [plan/features/feature-83-colors-styles-and-settings-from-the-shared-library.md](../../plan/features/feature-83-colors-styles-and-settings-from-the-shared-library.md)

*✅ Built (2026-12-03); in Unreleased.*

### Context

[Feature 82](feature-82-the-basic-modules-and-logging-from-the-shared.md) took the basic modules and logging from `mamadingleberry-app`. The library also has the look (`core.palette`, `core.styles`, `ui.theme`, `ui.style`, `ui.compat`, `ui.cursor`) and settings (`core.settings`, with the schema as an argument, and `PinnedSettings`, which was Proccoli's `ProfileSettings` in `core/profile.py`). Proccoli keeps its own copies until they move.

### Options

| Option | How | For | Against |
|---|---|---|---|
| 1 (recommended) | A module at a time, smallest and most alike first, settings last | each build checked alone; a difference shows up in the module that has it | seven builds to check |
| 2 | All at once | one build | a difference in the look is hard to trace to its module |

### Decision

Option 1, as the migration guide says (the user, 2026-12-03).

### How each piece moved

- **`cursor`:** the same but for the docstring; imported by the sidebar, the Overview and GPU pages, the legend and the busiest tables.

- **`styles`:** the same code; only its docstring and two comments differ. The 22 tinted styles and their ids (the schema's `color-scheme` nicks) are the library's now; `ui/theme.py`, the Appearance preferences and the tests import them from there.
- **`compat`:** the library's adds `has_sections()` (GTK 4.12's list headers) and names GTK 4.10 as the floor; the rest is the same. The window, the app, the CSS loader, the tables and the test helpers import it from there. `test_static.PlatformFloorTest` still checks Proccoli's own modules for unguarded newer libadwaita classes.
- **`palette`:** the 21 palettes and every function are the same; the library adds `simulate`, `lab` and `closest_pair` (Machado et al.'s color-blindness simulation and the CIELAB distance), which Proccoli's tests had copies of. The theme, the graphs, the Appearance preferences and the tests import it from there.
- **`theme`:** the same, except that the library's `Theme` takes the settings keys and `entry_count` (the list entries that get a color rule, none by default). Proccoli builds it with `ui/style.py`'s `new_theme()`, which asks for 24, the sidebar's `ENTRY_CSS_COUNT`.
- **`style`:** the library's has the loading (`load_css`, `install_css(css)`) and `ThemeCss`, whose `shutdown()` may run twice; Proccoli's `ui/style.py` keeps only what's its own: its CSS rules and `add_source_icons()` for a source checkout.
- **`settings`:** the library's `Settings` takes the schema as an argument; Proccoli's `core/settings.py` is a subclass that names it (`load()`, `in_memory()`, `for_tests()`, `in_memory_gio()` keep their old signatures, so the ~80 callers didn't change), with `migrate()` and `REFRESH_SPEED_TO_INTERVAL`. Without a source checkout, in-memory settings (the machine recorder) parse the installed XML (`installed_schema_path()`: `GSETTINGS_SCHEMA_DIR`, then `XDG_DATA_DIRS`) where they read the compiled schema before; a test checks the two descriptions match. `ProfileSettings` is now the library's `PinnedSettings` with the profile's pins, keeping `.profile` for `profile_of()`; `is_pinned` is the library's.

### Trade-offs

Proccoli's look now changes when the library's does: a change there needs Proccoli's screenshots compared, light and dark. What stays Proccoli's: the entry colors' meaning, its schema, Preferences' layout.

**Project overview window:** nothing: this is a refactor with no new work-log data.

# Feature 90: The sidebar meter from the app library

Plan: [plan/features/feature-90-the-sidebar-meter-from-the-app-library.md](../../plan/features/feature-90-the-sidebar-meter-from-the-app-library.md)

*✅ Built (2026-12-04); in Unreleased.*

**Where it stands:** Built (2026-12-03) on the library's fix, which shipped in its v0.6.0; Proccoli's packages require that version since 2026-12-04 (`packaging/app-library-version`).

**Project overview window:** nothing: this is a refactor with no new work-log data.

### Context

[Feature 84](feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md) moves Proccoli's chart widgets to `mamadingleberry-app` a piece at a time. In F84.6 the library's `Meter` turned out to read its entry color count from the window's theme (`theme_of(self)`), when the color is set. The sidebar sets it as it builds a meter, before the meter is in a window (`SidebarItem.meter`, the group's member bars), so the library's meter adds no `entry-color-<i>` class then. The sidebar colors every entry again once it's in the window (`Sidebar.assign_colors`), so Proccoli's bars kept their colors in practice (a test window showed it, with and without the fix), but only because of that second pass. Proccoli's own meter wraps at a fixed `ENTRY_CSS_COUNT` (24) instead, which needs no window.

### Options

| Option | For | Against |
|---|---|---|
| **The library's meter keeps the index and applies it when it gets a window** (`notify::root`), chosen | Works however an app builds its meters; one fix for every app | A library change and build first |
| Proccoli sets the color after adding the meter | No library change | Fragile: every caller must order it right, group members too |

### Decision

The user, 2026-12-03: the library is fixed by the user's agent working there (the library's Bug 12: the meter keeps its index and colors the bar in `do_root`); this Feature then moves Proccoli onto it.

### How it's built

`sidebar.py` and `pages/overview.py` import `Meter`, `MeterType` and the meter heights from `mamadingleberry_app.ui.widgets.meter`; `ENTRY_CSS_COUNT` (24) moved to `ui/style.py`, which gives it to the `Theme`; `ui/widgets/meter.py` and its tests went (the library has them, and the test of a color set before the window). The library's meter draws with the library's `SidebarGraph` until Proccoli's graph moves (Feature 84's F84.7); nothing checks the class. `WindowGroupsTest` checks that every group member's bar and an entry's bar keep an `entry-color-<i>` in *Progress Bar* mode: a guard on Proccoli's colors, not a proof of the library's fix, since the sidebar's second pass colors them either way.

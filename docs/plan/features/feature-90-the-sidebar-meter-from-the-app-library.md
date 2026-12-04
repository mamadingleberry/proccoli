# Feature 90: The sidebar meter from the app library

Design note: [design/features/feature-90-the-sidebar-meter-from-the-app-library.md](../../design/features/feature-90-the-sidebar-meter-from-the-app-library.md)

*✅ Built (2026-12-04); in Unreleased.*

**Where it stands:** Done. The library's fix (its Bug 12) shipped in mamadingleberry-app v0.6.0, and Proccoli's packages now require 0.6.0.

**Asked for (2026-12-03):** while moving the meter in [Feature 84](feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md)'s F84.6, the library's `Meter` lost the sidebar's entry colors; the user: "I'm working with an agent in that library. Log a feature to migrate to it once complete."

**Goal:** the sidebar's meter (area chart or progress bar) comes from `mamadingleberry_app.ui.widgets.meter`, every *Progress Bar* meter keeps its entry's color, and Proccoli's `ui/widgets/meter.py` goes.

**Decided:**
- 2026-12-03: the library is fixed first, by the user's agent there; Proccoli keeps its meter until then (the user).
- 2026-12-03: the fix is in the library checkout (its Bug 12, on its own branch, with PR #57 to merge before the library's package has it); the user: pick "Fix it in the library".

**Found in F90.2 (2026-12-03):** the new sidebar check passes with the old library too: the sidebar colors its entries again once they're in the window (`assign_colors`), so Proccoli's bars never lost their colors in practice. The check stays as a guard; the library's test proves the fix.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F90.1 ✅ | Wait for the library's fix: a meter keeps the color set before it's in a window and applies it once it is; a library build with it | the library's test of that case |
| F90.2 ✅ | Proccoli imports `Meter` and `MeterType` from the library; `ENTRY_CSS_COUNT` moves to `ui/style.py` (the theme's entry count); `meter.py` goes; the tests the library has go | a sidebar test: in *Progress Bar* mode, every entry's bar has its `entry-color-<i>`, grouped members too; `make check` |
| F90.3 ✅ | The screenshots compared (`wide-progress-meters` most of all); `make deb` with the library's new package | screenshots unchanged |

**F90.3 (2026-12-04):** the library hasn't changed since Feature 84's screenshot comparison that morning, which already drew the library's meter, so that run stands for this one; `wide-progress-meters` shows every bar in its entry's color, grouped graphics cards included. `packaging/app-library-version` raised from 0.5.1 to 0.6.0, the release with the fix (0.5.1 already had every module Proccoli imports); `make deb` built both packages with `mamadingleberry-app (>= 0.6.0)`.

# Feature 23: Icons Only on narrow windows

Design note: [design/features/feature-23-icons-only-on-narrow-windows.md](../../design/features/feature-23-icons-only-on-narrow-windows.md)

*✅ Built; in v0.9.0.*

**Goal:** a narrow window keeps a sidebar when one fits, and the main
menu always shows the sidebar mode the user chose.

**Seen:** "the Icon-only sidebar view autohides (ie. forcibly changes the
sidebar view in the menu to Hidden) when the viewing window isn't wide
enough" (raised as a bug, kept as a feature to find a solution).

**Before:** below 780 sp (`window.COLLAPSE_CONDITION`, Resources' breakpoint)
the `Adw.OverlaySplitView` collapses, whatever the sidebar style; a
collapsed sidebar is an overlay, closed until asked for
(`SidebarVisibility._on_collapsed`). The menu's mode is worked out from
what's shown (`mode_of(show_sidebar, style)`), so it reads *Hidden*,
though the user chose *Icons Only* (or *Full*), and their choice
(`sidebar-shown`, `sidebar-style`) is untouched and comes back when the
window widens. The breakpoint was made for the full sidebar (about
220 px); the icons-only one is about 56 px and would fit beside the
content far below 780 sp.

**Ways to do it:**

| | How | For | Against |
|---|---|---|---|
| A | **Icons Only never collapses:** the 780 sp breakpoint applies to *Full* only; with icons the sidebar stays beside the content down to the window's minimum width | Simple; what the user chose stays on screen | Very narrow windows (phones, tiled quarters) lose ~56 px to it |
| B | **Step down before hiding:** *Full* becomes icons-only below 780 sp, and only below a second, much narrower breakpoint (about 400 sp) does the sidebar fold into an overlay; widening restores the step above | Uses the room there is; the user still sees a sidebar on half-screen windows | Two breakpoints, and a style the window chose that isn't the user's setting (must not be saved) |
| C | **Truthful menu:** whatever folds away, the menu keeps the user's mode marked, with a note ("folded away: the window is narrow"), and picking it again opens the overlay | Fixes the confusing *Hidden* alone; small | The sidebar is still gone on narrow windows |

**Recommendation:** B with C: icons-only between the two breakpoints
(A's benefit for icon users at every width above 400 sp), and the menu
always showing the user's choice. The width decisions go in a pure,
display-free function so tests need no window.

| Step | Create / change | Test |
|---|---|---|
| F23.1 | `ui/sidebar_style.py`: `effective_layout(width_sp, chosen_mode) -> (shown style, beside or overlay)` | Unit, table-driven: Full above 780; icons 400–780; overlay below 400; Icons Only beside down to 400; Hidden stays hidden |
| F23.2 | `ui/window.py`: a second `Adw.Breakpoint`; `SidebarVisibility` applies `effective_layout` and never saves a style the window chose | UI: at 1024, 700 and 360 px wide: what's shown, and the settings unchanged |
| F23.3 | The menu marks the user's mode; folded away, a disabled note under it says why | UI: at 360 px with *Icons Only* chosen, the menu marks *Icons Only* |
| F23.4 | `shoot.py` scenes for the three widths; README (*Sidebar*), DESIGN | `make ui-test` |

**Settled:** the user asked for Feature 23 to be built ("do … 23")
without answering the questions below, so the recommendation was taken:
**B with C**, the narrow breakpoint at **400 sp**, and *Full* steps down
to icons on a narrow window.

**As built:** `sidebar_style.shown_style(style, Width)` (pure);
`SidebarVisibility.set_narrow`, the user's mode always marked, and
*Show the Sidebar* in the menu while folded away (C's note, as an item
that opens the overlay, rather than a disabled line); two breakpoints in
`MainWindow`.

| Step | Done | Test |
|---|---|---|
| F23.1 | `Width`, `shown_style`, `NARROW_CONDITION`, `FOLD_CONDITION` | `WidthTest` |
| F23.2 | Two breakpoints; `set_narrow`; the style the window chose never saved | `test_a_narrow_window_steps_full_down_to_icons_without_saving_it`, `test_hidden_stays_hidden_on_a_narrow_window`, `test_three_widths` (1024, 700, 360 px), `test_narrow_window_keeps_icons_then_folds_away` |
| F23.3 | The menu marks the user's mode; *Show the Sidebar* while folded | `test_folded_away_the_menu_still_marks_the_users_mode`, `test_sidebar_modes_follow_go_to_in_the_main_menu` |
| F23.4 | User guide, §9.2, §2; screenshots | `make check`, `make screenshots` |

**Found while doing it:**
- libadwaita applies only the last matching breakpoint, so the folding
  one is added after the narrow one, and the narrow one reports through
  its `apply` and `unapply` signals rather than a setter.
- `test_narrow_window_collapses` pinned the old fold at 700 px; it's now
  `test_narrow_window_keeps_icons_then_folds_away`.

**Open questions (asked before it was built; the answers above were the defaults):**
1. A, B, C, or B with C?
2. For B: is about 400 sp right for the narrow breakpoint, or should the
   sidebar fold away only at the window's minimum width?
3. Should a narrow window step *Full* down to icons at all, or keep
   *Full* until it must fold away (A's rule for both styles)?

**Cost:** 20 min; 37 model calls; 21,071 output tokens, 42,507 new input tokens, 15,874,447 cached input tokens re-read; ~$3.94 at API prices (much of it waiting on the headless screenshot run).

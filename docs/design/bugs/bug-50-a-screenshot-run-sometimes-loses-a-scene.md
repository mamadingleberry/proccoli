# Bug 50: A screenshot run sometimes loses a scene

Plan: [plan/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md](../../plan/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md)

*✅ Fixed (2026-12-04); in Unreleased.*

**Project overview window:** nothing: only the screenshot tool changed.

### Cause

GTK draws nothing for a window whose layout is out of date: a scene
that failed printed `Trying to snapshot AdwDialogHost … without a current
allocation`, and drawing the window's tree directly (its own `snapshot`,
`snapshot_child`) gave nothing either. The window was mapped and drew a
frame a second the whole time it waited.

The demo's readings come four times a second in screenshots (the
ticker's 250 ms), and each one changes the window, which asks for a new
layout. Headless Broadway draws about one frame a second, slower on a
busy machine, so between frames a layout is nearly always waiting, and
`shoot()` took its shot between frames. Asking for a redraw (the
library's `shots.snapshot`, its Bug 13 fix) doesn't help: the next frame
lays out, and the next reading makes the layout stale again.

Reproduced by shooting seven of the scenes that went missing
(`wide-placeholder`, `offline-dark`, `memory-light`, `battery-light`...)
on two CPU cores kept busy (`taskset -c 0,1` beside four to six busy
loops): 4 failures in 15 shots, and 6 in 21, each with nothing painted
after 20 seconds.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | First make `shoot.py` say which scene failed and why, then fix the cause it shows | a fix aimed at the real cause | two steps |
| 2 | Retry a failed scene once | quick | hides the cause; a real failure is retried too |

### Decision

Option 1 (2026-12-04, with the user's choice to fix Bug 50).

### Fix

`shoot_settled(win, ticker, path, widget)` in `tests/ui/shoot.py` stops
the ticker, asks for a layout, waits 1.5 s, then saves the window with
the library's `shots.snapshot` (which also asks for a redraw while
nothing is painted), allowing `PAINT_TIMEOUT` (20 s). The picture is the
window as the last reading left it. `shoot.py`'s own `snapshot` and its
retry loop are gone. A scene that still fails says why: `FAIL <scene>
(1024×768): nothing painted in 20 s (mapped: …, frames drawn while
waiting: …)`.

With the fix, on the same busy cores: no failures in 20 shots, and no
*without a current allocation* warnings.
Three full runs in a row saved all 100 window and terminal scenes
each time. The browser view's picture failed in all three, for another
reason: [Bug 52](bug-52-the-browser-views-picture-cant-start-firefox.md).

`test_ui_shoot.py`'s
`test_a_window_whose_readings_keep_changing_is_saved` changes a label
every 20 ms and saves the window through `shoot_settled`; it fails when
the readings keep going (a ticker whose `stop` does nothing), three
times out of three, and passes with the fix.

# Bug 50: A screenshot run sometimes loses a scene

Design note: [design/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md](../../design/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md)

*✅ Fixed (2026-12-04); in Unreleased.*

**Seen (2026-12-03):** during [Feature 84](../features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md)'s comparisons, every full `tests/ui/shoot.py` run on the headless display exited 1 and saved 98 or 99 of its 100 pictures. A different scene was missing each time (`battery-light`, `wide-placeholder`, `offline-dark`...), so the code under test isn't the cause.

**Cause:** found; it's in the [design note](../../design/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md#cause).

## Steps

| Step | Create / change | Test |
|---|---|---|
| B50.1 ✅ | `shoot.py` names each scene it couldn't save, with the reason (a timeout waiting for the window to settle, an exception) | a run's output |
| B50.2 ✅ | Find the cause from those lines over a few runs; prove it with a test that fails | `test_shoot.py` or a UI smoke test, red first |
| B50.3 ✅ | Fix it, so a full run saves every scene and exits 0 | three full runs in a row (2026-12-04): 100 of 100 window and terminal scenes each time; each still exited 1, from the browser view's picture ([Bug 52](bug-52-the-browser-views-picture-cant-start-firefox.md)), a separate cause |

## Regression test

`tests/test_ui_shoot.py`: `test_a_window_whose_readings_keep_changing_is_saved` (red without the fix, green with it).

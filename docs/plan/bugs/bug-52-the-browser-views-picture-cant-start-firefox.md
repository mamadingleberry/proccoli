# Bug 52: The browser view's picture can't start Firefox

Design note: [design/bugs/bug-52-the-browser-views-picture-cant-start-firefox.md](../../design/bugs/bug-52-the-browser-views-picture-cant-start-firefox.md)

*Open.*

**Seen (2026-12-04):** every full `tests/ui/shoot.py` run on the
headless display ends with *Firefox didn't open its remote port* and
exits 1, after saving every window and terminal scene; the
`browser-dashboard-light` picture isn't taken.

**Cause:** in the [design note](../../design/bugs/bug-52-the-browser-views-picture-cant-start-firefox.md#cause).

## Steps

| Step | Create / change | Test |
|---|---|---|
| B52.1 | The fix the user chooses from the design note's options | `make screenshots` takes `browser-dashboard-light` and exits 0 |
| B52.2 | A picture that can't be taken is reported as FAIL with the reason, and the run goes on | a test of `browser_shot.shoot` with a Firefox that never opens its port |

## Regression test

To be written in B52.2.

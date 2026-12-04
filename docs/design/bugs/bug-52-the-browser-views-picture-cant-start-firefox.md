# Bug 52: The browser view's picture can't start Firefox

Plan: [plan/bugs/bug-52-the-browser-views-picture-cant-start-firefox.md](../../plan/bugs/bug-52-the-browser-views-picture-cant-start-firefox.md)

*Open.*

**Project overview window:** nothing yet.

### Cause

`tests/run-headless.sh` sets `DBUS_SESSION_BUS_ADDRESS=disabled:`, so
no test reaches the desktop's session bus. `tests/ui/browser_shot.py`
starts Firefox inside that environment, and on Ubuntu `/usr/bin/firefox`
runs the Firefox snap, which needs the session bus to start: with the
bus turned off it stops at once with `… is not a snap cgroup for tag
snap.firefox.firefox`. Marionette's port never opens, `browser_shot`
raises *Firefox didn't open its remote port* after 30 s, and the
exception ends `shoot.py`'s run with exit 1, after every window and
terminal scene is saved.

It fails every time (found 2026-12-04 while checking
[Bug 50](bug-50-a-screenshot-run-sometimes-loses-a-scene.md)'s fix);
started by hand with the session bus, the same Firefox, profile and
`user.js` listen on the chosen port.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | The runner keeps the desktop's bus address in a variable of its own; `browser_shot` gives it back to Firefox only | the browser picture works again; every other test keeps no session bus | headless Firefox can reach the desktop's session bus (it's started with `--no-remote` and a fresh profile) |
| 2 | Start Firefox under `dbus-run-session`, a private bus of its own | nothing reaches the desktop | the snap may want the user's systemd, not a private bus; to be tried |
| 3 | A browser picture that can't be taken is reported as FAIL with the reason, not an exception | the run ends and names what failed | the picture still isn't taken |

### Decision

**Chosen by the user (2026-12-04):** option 1. The runner keeps the
desktop's bus address aside, and only the browser picture's Firefox gets
it back; every other test keeps no session bus. Not built yet.

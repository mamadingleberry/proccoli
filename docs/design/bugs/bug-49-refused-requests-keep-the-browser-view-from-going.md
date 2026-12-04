# Bug 49: Refused requests keep the browser view from going idle

Plan: [plan/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md](../../plan/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md)

*✅ Fixed (2026-12-03); in Unreleased.*

### Cause

`WebServer._handle` reset `last_request` as its first line, so every request counted as use, refused or not. Another user sending a request every few minutes kept a socket-started `proccoli --web` from leaving after 5 idle minutes. Only a nuisance: the process table is still let go 30 s after a page last asked.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | Reset `last_request` only once the gate lets a request in | One line; refusals cost nothing | None |

### Decision

Option 1, by the user on 2026-12-03 (Spike 20).

**Project overview window:** nothing; it doesn't show the browser view.

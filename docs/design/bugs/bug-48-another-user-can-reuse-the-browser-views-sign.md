# Bug 48: Another user can reuse the browser view's sign-in

Plan: [plan/bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md](../../plan/bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md)

*✅ Fixed (2026-12-03); in Unreleased.*

### Cause

`Gate` held one token for good and gave every page the same cookie, `HMAC(token)`, with no `Max-Age` and no expiry on the server. A host-only cookie for `127.0.0.1` is sent to every port on that address (cookies ignore ports, and so does `SameSite`'s "site"), and the view's port is shared by every user and free while its socket is stopped. Another local user's listener that the victim's browser loaded got the cookie and could read the victim's history and processes for as long as the token lasted, which was for ever. The token itself, in the address *Open in Browser* hands to `xdg-open`, could also be caught from `/proc/*/cmdline` or the browser's history.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | A single-use token (replaced in the file at each sign-in) and a random cookie per sign-in, kept in the server's memory for 12 hours | A caught token or cookie is worth little: a used token nothing, a cookie only until it ends or the server stops; small and testable | A page open more than 12 hours, or past a restart of the view, must be opened again from Proccoli |
| 2 | Drop the cookie: the page keeps its session in `sessionStorage` (per origin, so per port) and sends it as a header, and on `/api/live` in the query | Nothing a browser sends to another port | `app.js` reworked; the session in `/api/live`'s address |
| 3 | A port of each user's own (from the uid) | No two users share the port | Doesn't stop the cookie reaching other ports |

### Decision

Option 1, by the user on 2026-12-03 (Spike 20: "Bugs, fix before release"). Option 2 stays open if a stronger binding to the port is ever wanted.

`Gate(port, token_file, monotonic=)`: `token_matches` reads the file each time (the window writes it, the server uses it up), `start_session` calls `renew_token` and records a `secrets.token_urlsafe(32)` cookie with its end time; `cookie_matches` drops the ended ones and compares against every live one in constant time. Several pages can be signed in at once, each with its own cookie. A token renewed between the window reading it and the page using it (two *Open in Browser* at once) leaves the slower page *Locked*; opening it again fixes it.

**Project overview window:** nothing; it doesn't show the browser view.

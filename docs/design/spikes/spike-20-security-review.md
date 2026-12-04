# Spike 20: Security review

Plan: [plan/spikes/spike-20-security-review.md](../../plan/spikes/spike-20-security-review.md)

*✅ Answered (2026-12-03): two Bugs, fixed.*

## Looked at

- The diff from v1.3.0 to `a147c11` in `src/`, `packaging/`, `data/` and `.github/`: above all the browser view (`web/`, `proccoli-web.socket` and `.service`, `--url`), the readings protocol and recorder client (`protocol/`, `client/recorder.py`, the D-Bus `Describe`, `Listen` and `Message` methods), Bluetooth (BlueZ over D-Bus, the `hci_dev_info` ioctl), packaging and the CI workflow.
- GitHub's alerts for `mamadingleberry/proccoli`: Dependabot 0, code scanning 0, secret scanning 0 open. `check_forge.py`: `actions/checkout` now pinned by commit; `branch.require_ci` is off (a branch rule the repository-setup skill asks about).
- `check_privacy.py`: OK.
- Dependencies: Proccoli uses the system's Python, GTK and libadwaita packages, which `apt` keeps current; nothing for `pip-audit`. `pip-audit`, `gitleaks` and `trufflehog` aren't installed; GitHub's secret scanning covers the history.

## Findings

| # | Severity | Finding |
|---|---|---|
| S1 | Medium | **The browser view's sign-in never changes and isn't tied to its port.** `web/access.py` makes the token once and keeps it; the cookie is a fixed HMAC of it with no expiry (`cookie_value`, `set_cookie`). Browsers send a cookie for `127.0.0.1` to every port there, and the view's port (8737) is the same for every user and free while the socket is stopped. Another local user who listens on any 127.0.0.1 port (or on 8737 while it's free) and gets the victim's browser to load it receives the cookie, and can replay it for as long as the token lasts: lasting read access to the victim's history and process list. Fix: a random session cookie kept in memory, new each time the view starts, with a lifetime; a token used once (replaced after `/api/session` lets a page in); a port of each user's own (from the uid) worth weighing. |
| S2 | Low | **The token travels in the address.** *Open in Browser* hands `http://127.0.0.1:8737/#TOKEN` to the browser through `xdg-open`, so it's briefly in a process's command line (readable by other users where `/proc` isn't `hidepid`), and the browser's history keeps the visit before the page removes the fragment. Fixed by S1's single-use token: a captured one is worth nothing. |
| S3 | Low | **Refused requests keep the view running.** `WebServer._handle` resets `last_request` before the sign-in check, so another user's refused requests every few minutes stop the socket-started view from exiting when idle. Only a nuisance: the process table is still let go after 30 s. Fix: reset it only for requests that pass. |

Checked and sound: the gate (GET and HEAD only, `Host` pinned against DNS rebinding, `Origin` checked, constant-time comparisons, a 256-bit token never logged); listening on 127.0.0.1 only; static files and guide pages from fixed tables (no path traversal); strict headers (CSP `default-src 'none'`, `nosniff`, `DENY`, `no-store`); names set with `textContent` in the page; the token file `0600`; the guide's Markdown escaped; the new D-Bus methods under the group-only policy with the subscriber limit; every protocol field type-checked; Bluetooth names shown without markup, addresses kept only as keyed hashes, no Bluetooth tool run; `systemctl` run with fixed arguments; the web service unit sandboxed; CI with read-only permissions and no untrusted input in `run:`.

No critical or high findings.

## Options

| Option | For | Against |
|---|---|---|
| *1 (recommended)* A Bug for S1 with S2 (one change to the sign-in), and a Bug for S3; both fixed before the next release | The browser view's sign-in can't be reused by another user; small, testable changes | A page left open past the cookie's lifetime has to be opened again from Proccoli |
| 2 The same Bugs, fixed after the migration's first steps | The migration to the shared library starts sooner | The view keeps a reusable sign-in until then |
| 3 A Bug for S1 and S2 only; S3 left as a note | Less to do | Another user can keep the view from going idle |

## Answer

Option 1, by the user on 2026-12-03: [Bug 48](../bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md) (S1 and S2: a single-use token and a random cookie per sign-in that lasts 12 hours) and [Bug 49](../bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md) (S3), both fixed straight away.

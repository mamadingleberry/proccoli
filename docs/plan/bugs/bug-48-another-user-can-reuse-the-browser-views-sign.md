# Bug 48: Another user can reuse the browser view's sign-in

Design note: [design/bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md](../../design/bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md)

*Fixed.*

**Seen (2026-12-03):** the security review ([Spike 20](../spikes/spike-20-security-review.md), S1 and S2): "the browser view's sign-in never changes and isn't tied to its port".

**Cause:** `web/access.py` made the token once and kept it, and the cookie was a fixed HMAC of it with no lifetime. Browsers send a `127.0.0.1` cookie to every port there, so another local user's listener could catch it and replay it for good; a token caught on its way to the browser (`xdg-open`'s command line, the browser's history) worked for good too. Proven by `test_a_token_lets_a_page_in_once`, which fails with the renewal taken out.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B48.1 ✅ | `Gate` reads the token file at each sign-in; `start_session` puts a new token in the file and gives a random cookie kept in memory for `SESSION_S` (12 h); `cookie_value` removed; `run.py` and `tests/ui/browser_shot.py` pass the file | `test_web.py`: `test_a_token_lets_a_page_in_once`, `test_each_sign_in_gets_a_random_cookie_of_its_own`, `test_a_cookie_stops_working_when_its_time_is_up`, `test_a_cookie_from_an_earlier_run_is_refused`; `GateTest` and `ServerTest` moved to a token file |
| B48.2 ✅ | The user guide's browser page, `DESIGN_API.md`, `10-runtime-flow.md`, `DESIGN_SECURITY.md` (T22) | `make check` |

## Regression test

`test_a_token_lets_a_page_in_once`: a token that signed a page in is refused the second time; red with `start_session`'s `renew_token` taken out, green with it.

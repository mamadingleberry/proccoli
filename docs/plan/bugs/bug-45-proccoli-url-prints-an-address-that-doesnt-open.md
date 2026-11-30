# Bug 45: proccoli --url prints an address that doesn't open

Design note: [design/bugs/bug-45-proccoli-url-prints-an-address-that-doesnt-open.md](../../design/bugs/bug-45-proccoli-url-prints-an-address-that-doesnt-open.md)

*Fixed (2026-11-30); ships in the next release.*

**Seen (2026-11-30):** by the user, asking for the browser view's
address on their 1.4.0 install: `proccoli-web.socket` was inactive, so
the address `proccoli --url` prints wouldn't load, though the user
guide says to open it.

**Cause:** `--url` prints the address without starting the browser view
(the design note has the detail).

## Steps

| Step | Create / change | Test |
|---|---|---|
| B45.1 | `web/opener.py`: `start_socket(system)`; `web/run.py`: `show_url` starts it (default port only) and says why when it can't; `metrics.py` passes a `System` and prints the warning on stderr | `test_web`: `UrlTest` |
| B45.2 | The guide (*In a browser*, *The terminal*), the man page, `DESIGN_API.md` | `test_docs`, `make man` |

## Regression test

`tests/test_web.py` `UrlTest.test_url_starts_the_browser_view`: with a
fake `System`, `show_url` runs `systemctl --user start
proccoli-web.socket` before giving the address. It fails before the fix
(nothing is run), passes after.

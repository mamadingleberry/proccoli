# Bug 49: Refused requests keep the browser view from going idle

Design note: [design/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md](../../design/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md)

*✅ Fixed (2026-12-03); in Unreleased.*

**Seen (2026-12-03):** the security review ([Spike 20](../spikes/spike-20-security-review.md), S3): "refused requests reset the idle timer".

**Cause:** in the [design note](../../design/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md). Proven by `test_refused_requests_dont_keep_it_running`, red before the fix.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B49.1 ✅ | `last_request` set only after the gate lets a request in | `test_web.py` `test_refused_requests_dont_keep_it_running` |
| B49.2 ✅ | `DESIGN_SECURITY.md` (T23), `10-runtime-flow.md` | `make check` |

## Regression test

`test_refused_requests_dont_keep_it_running`: refused requests every 30 s for 90 s, and the view still leaves after its 60 s idle time.

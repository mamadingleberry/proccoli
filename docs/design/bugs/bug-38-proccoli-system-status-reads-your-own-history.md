# Bug 38: `proccoli --system --status` reads your own history

Plan: [plan/bugs/bug-38-proccoli-system-status-reads-your-own-history.md](../../plan/bugs/bug-38-proccoli-system-status-reads-your-own-history.md)

*Open.*

**Cause in the code:** `metrics.status(history_path, ...)` is called with the user's path; `--system` only changes the path for recording.

**Fix:** `--system --status` passes the machine history's path (and says when it can't read it, not being in the `proccoli` group); a test for each.

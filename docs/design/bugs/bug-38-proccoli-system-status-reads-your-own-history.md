# Bug 38: `proccoli --system --status` reads your own history

Plan: [plan/bugs/bug-38-proccoli-system-status-reads-your-own-history.md](../../plan/bugs/bug-38-proccoli-system-status-reads-your-own-history.md)

*Fixed; in Unreleased.*

**Cause in the code:** `metrics.status(history_path, ...)` is called with the user's path; `--system` only changes the path for recording.

**Fix:** `status_path(args, env)` picks the machine history (`machine_history_path`) with `--system`, else the user's; `status()` catches `OSError` and `sqlite3.Error` when opening it and says only root and the `proccoli` group can read it (exit 1).

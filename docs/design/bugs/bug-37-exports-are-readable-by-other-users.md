# Bug 37: Exports are readable by other users

Plan: [plan/bugs/bug-37-exports-are-readable-by-other-users.md](../../plan/bugs/bug-37-exports-are-readable-by-other-users.md)

*Open.*

**Cause in the code:** `history_export.py` `os.open(..., 0o644)` (two places) and `path.mkdir(parents=True)`.

**Fix:** files `0o600`, the folder `0o700` (the data standard's defaults for user data); a test that checks both modes, and the user guide's *Files and privacy* says so.

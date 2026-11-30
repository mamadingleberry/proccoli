# Bug 37: Exports are readable by other users

Plan: [plan/bugs/bug-37-exports-are-readable-by-other-users.md](../../plan/bugs/bug-37-exports-are-readable-by-other-users.md)

*Fixed; in Unreleased.*

**Cause in the code:** `history_export.py` `os.open(..., 0o644)` (two places) and `path.mkdir(parents=True)`.

**Fix:** `EXPORT_FILE_MODE = 0o600` for both files; `new_folder` makes the folder and then sets `0o700`, so the umask can't widen it.

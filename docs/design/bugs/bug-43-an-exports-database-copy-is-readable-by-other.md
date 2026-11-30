# Bug 43: An export's database copy is readable by other users

Plan: [plan/bugs/bug-43-an-exports-database-copy-is-readable-by-other.md](../../plan/bugs/bug-43-an-exports-database-copy-is-readable-by-other.md)

*Fixed in v1.3.0.*

### Cause

`export_range` (`core/history_export.py`) wrote the database copy with `HistoryDb.backup_to(path)`, which opens the target with `sqlite3.connect`. SQLite creates a new file with `0666` less the umask: `0644` on a usual system. The CSVs and `export.json` go through `_write`, which opens with `O_EXCL` and `EXPORT_FILE_MODE` (`0600`), so only the copy differed. [Bug 37](bug-37-exports-are-readable-by-other-users.md) made the folder `0700`, which keeps it private in place.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | Create the empty file `0600` with `O_EXCL` first; the backup writes into it | Never readable by others, not even for a moment; SQLite gives its journal the database file's mode | One more line |
| 2 | `chmod 0600` after the backup | Simple | Readable by others while it's written |
| 3 | Set the mode inside `HistoryDb.backup_to` | One place | The database layer would decide an export's privacy |

### Decision

Option 1, by the user (2026-11-30: "Bug, fix before 1.3.0"). [DESIGN_SECURITY.md](../DESIGN_SECURITY.md)'s T21 names the new test.

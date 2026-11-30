# Bug 43: An export's database copy is readable by other users

Design note: [design/bugs/bug-43-an-exports-database-copy-is-readable-by-other.md](../../design/bugs/bug-43-an-exports-database-copy-is-readable-by-other.md)

*Fixed in v1.3.0.*

**Seen (2026-11-30):** by the security review ([Spike 6](../spikes/spike-06-security-review.md), finding S1): with *Include the database*, the copy is `0644` while every other exported file is `0600`.

**Cause:** `HistoryDb.backup_to` lets SQLite create the copy, with the umask's mode. The export folder is `0700`, so nobody else reaches it in place; copied or moved out, it's readable by everyone.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B43.1 | `core/history_export.py`: create the copy `0600` (`O_EXCL`) before the backup writes into it | `test_the_database_copy_is_readable_only_by_you` |

## Regression test

`tests/test_history_export_range.py` `test_the_database_copy_is_readable_only_by_you`: exports with the database under a `022` umask and checks the copy is `0600`. It failed before the fix (`0644`), passes after, and fails again with the fix reverted.

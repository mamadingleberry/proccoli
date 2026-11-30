# Bug 37: Exports are readable by other users

Design note: [design/bugs/bug-37-exports-are-readable-by-other-users.md](../../design/bugs/bug-37-exports-are-readable-by-other-users.md)

*Fixed; in Unreleased.*

**Seen (2026-11-29):** found while writing the security overview: *Export Statistics* writes its files readable by everyone (`0644`), and its folder with the default permissions, while the history they come from is readable only by you.

**Cause:** `core/history_export.py` opens each file with mode `0o644`, and makes the folder with `mkdir(parents=True)`.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B37.1 | `history_export.py`: files `0o600` (`EXPORT_FILE_MODE`), the folder `0o700` whatever the umask | `DeviceInfoExportTest.test_an_export_is_readable_only_by_you` (`tests/test_history_store.py`) |
| B37.2 | The user guide's *Files and privacy*: exports are readable only by you | `tests/test_docs.py` |

**Proof:** red `509 != 448` (the folder was `0o775`); green; reverted, red again; restored, green.

**Cost:** Bugs 36–40 measured together: 10.1 min; 66 model calls; 42,284 output tokens, 153,509 new input tokens, 8,104,344 cached input tokens re-read; ~$3.69 at API prices.

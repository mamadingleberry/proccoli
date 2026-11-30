# Bug 37: Exports are readable by other users

Design note: [design/bugs/bug-37-exports-are-readable-by-other-users.md](../../design/bugs/bug-37-exports-are-readable-by-other-users.md)

*Open.*

**Seen (2026-11-29):** found while writing the security overview: *Export Statistics* writes its files readable by everyone (`0644`), and its folder with the default permissions, while the history they come from is readable only by you.

**Cause:** `core/history_export.py` opens each file with mode `0o644`, and makes the folder with `mkdir(parents=True)`.

## Steps

To plan when it's fixed, with a regression test that fails first.

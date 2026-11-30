# Bug 38: `proccoli --system --status` reads your own history

Design note: [design/bugs/bug-38-proccoli-system-status-reads-your-own-history.md](../../design/bugs/bug-38-proccoli-system-status-reads-your-own-history.md)

*Open.*

**Seen (2026-11-29):** found while writing the API overview: `proccoli --system --status` reports the user's own history (`~/.local/state/proccoli/`) instead of the machine recorder's in `/var/lib/proccoli/`.

**Cause:** `--status` takes the user's history path whatever `--system` says.

## Steps

To plan when it's fixed, with a regression test that fails first.

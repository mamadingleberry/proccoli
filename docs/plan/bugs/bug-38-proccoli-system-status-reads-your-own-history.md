# Bug 38: `proccoli --system --status` reads your own history

Design note: [design/bugs/bug-38-proccoli-system-status-reads-your-own-history.md](../../design/bugs/bug-38-proccoli-system-status-reads-your-own-history.md)

*Fixed; in Unreleased.*

**Seen (2026-11-29):** found while writing the API overview: `proccoli --system --status` reports the user's own history (`~/.local/state/proccoli/`) instead of the machine recorder's in `/var/lib/proccoli/`.

**Cause:** `--status` takes the user's history path whatever `--system` says.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B38.1 | `metrics.status_path`: with `--system`, the machine history's path | `CommandLineTest.test_system_status_reports_the_machines_history` (`tests/test_metrics.py`) |
| B38.2 | `metrics.status`: says it can't read a history it isn't allowed to (only root and the `proccoli` group can), exit 1 | `CommandLineTest.test_status_says_when_the_history_is_unreadable` |

**Proof:** both red (a failure for the path, an `sqlite3.OperationalError` for the unreadable file); green; reverted, red again; restored, green.

**Cost:** Bugs 36–40 measured together: 10.1 min; 66 model calls; 42,284 output tokens, 153,509 new input tokens, 8,104,344 cached input tokens re-read; ~$3.69 at API prices.

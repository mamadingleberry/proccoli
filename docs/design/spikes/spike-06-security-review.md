# Spike 6: Security review

Plan: [plan/spikes/spike-06-security-review.md](../../plan/spikes/spike-06-security-review.md)

*✅ Answered: fix S1 before 1.3.0 (Bug 43, fixed).*

## Looked at

- The diff from v0.10.0 to `cd31388` in `src/`, `packaging/` and `data/`: the exports (`core/history_export.py`, `ui/export.py`, `HistoryDb.backup_to`), `--status` (`metrics.py`), the D-Bus service, `install.sh` and `build-deb.sh`, and the removal of Switch To (`core/windows.py`, the GNOME Shell extension, `ShellIntegration`).
- GitHub's alerts for `mamadingleberry/proccoli`: Dependabot 0, code scanning 0, secret scanning 0 open. `check_forge.py`: as configured.
- `check_privacy.py`: OK.
- Dependencies: Proccoli uses the system's Python, GTK and libadwaita packages, which `apt` keeps current; there's nothing for `pip-audit` to check.

## Findings

| # | Severity | Finding |
|---|---|---|
| S1 | Low | The database copy in an export (*Include the database*) is created with the umask's mode, `0644` on a usual system, while every other export file is `0600`. Today the export folder is `0700`, so nobody else can reach it; moved or copied out of the folder, it's readable by everyone. Checked: `new_folder` then a SQLite backup gives `0700` and `0644`. Fix: `chmod 0600` the copy (or create it with `os.open(..., 0o600)` first), and a test. |

Better since the last review:

- Switch To, the GNOME Shell extension and `wmctrl` are gone (Feature 61): no window titles on the session bus, and `install.sh` removes an old extension.
- Exports are private (Bug 37), and `proccoli --status` doesn't read your own history in place of the machine's (Bug 38).
- Releases build reproducibly and carry checksums (Feature 58).

No critical, high or medium findings.

## Options

| Option | For | Against |
|---|---|---|
| *1 (recommended)* A Bug for S1, fixed before 1.3.0 | A one-line fix and a test; exports stay as private as the history | A little more before the release |
| 2 A Bug for S1, fixed later | The release isn't held up | The copy stays `0644` in 1.3.0 |

## Answer

The user, 2026-11-30: "Bug, fix before 1.3.0". [Bug 43](../bugs/bug-43-an-exports-database-copy-is-readable-by-other.md) creates the copy `0600` before the backup, with a regression test.

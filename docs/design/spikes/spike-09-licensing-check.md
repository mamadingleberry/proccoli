# Spike 9: Licensing check

Plan: [plan/spikes/spike-09-licensing-check.md](../../plan/spikes/spike-09-licensing-check.md)

*✅ Answered: nothing to fix.*

## Looked at

- `check_license.py` (the plugin's, 1.20.1): the project's license and its declarations, and copied code in `vendor/`, `third_party/` and similar folders. It found no dependency manifest: Proccoli uses system packages only, with no `pyproject.toml` or `requirements.txt`.
- By hand, the packages `packaging/build-deb.sh` names as `Depends` and `Recommends`, since the script can't see them.

## Findings

| What | License | Result | Why |
|---|---|---|---|
| Proccoli's own declarations | 0BSD | passed | `check_license.py`: nothing to fix |
| Copied code | none | passed | No copied folders (the `vendor` files under `tests/fixtures/` are captured `/sys` files, not code) |
| `python3` | PSF-2.0 | fine | Permissive; Proccoli runs on it and ships none of it |
| `python3-gi`, `python3-gi-cairo` (PyGObject) | LGPL-2.1-or-later | fine | Imported at run time from the system, not copied or changed; the LGPL asks nothing of a program that only uses it |
| `gir1.2-glib-2.0`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`, `gir1.2-soup-3.0` | LGPL-2.1-or-later | fine | The same: system libraries loaded at run time |
| `pkexec` (polkit), `network-manager` | LGPL-2.0-or-later, GPL-2.0-or-later | fine | Separate programs Proccoli runs or talks to over D-Bus, never linked; their licenses don't reach it |
| `adduser` | GPL-2.0-or-later | fine | Run by the package's install script, a separate program |

This isn't legal advice; it's the plugin's check plus a reading of how each dependency is used.

## Options

| Option | For | Against |
|---|---|---|
| *1 Nothing to change (taken)* | Every finding passed | |
| 2 Add the system packages to `licensing.allow` | Records the reasoning in the settings | The script never sees them, so the entries would do nothing |

## Answer

Nothing to fix. Release 1.5.0 can go ahead.

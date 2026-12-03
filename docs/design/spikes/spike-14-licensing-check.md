# Spike 14: Licensing check

Plan: [plan/spikes/spike-14-licensing-check.md](../../plan/spikes/spike-14-licensing-check.md)

*✅ Answered: nothing to fix.*

## Looked at

- `check_license.py` (the plugin's, 1.20.1): the project's license and its declarations, and copied code. It found no dependency manifest, as in [Spike 9](spike-09-licensing-check.md): Proccoli uses system packages only.
- By hand, what changed since v1.5.0: no new `Depends` or `Recommends` (`packaging/` gained only the README installed with the guide), and the *Bluetooth* page's two new sources.

## Findings

| What | License | Result | Why |
|---|---|---|---|
| Proccoli's own declarations | 0BSD | passed | `check_license.py`: nothing to fix |
| Copied code | none | passed | No copied folders |
| BlueZ (`bluetoothd`) | GPL-2.0-or-later | fine | A separate program, read over D-Bus through the existing `gir1.2-glib-2.0` bindings; never linked or copied |
| The kernel's Bluetooth socket and `HCIGETDEVINFO` ioctl | GPL-2.0 (with the syscall note) | fine | Reached through Python's `socket` and `fcntl`; the struct layout is a fact of the interface, not copied code |
| The README in the guide | 0BSD | fine | Proccoli's own text |

This isn't legal advice; it's the plugin's check plus a reading of how each dependency is used.

## Options

| Option | For | Against |
|---|---|---|
| *1 Nothing to change (taken)* | Every finding passed | |

## Answer

Nothing to fix. Release 1.6.0 can go ahead.

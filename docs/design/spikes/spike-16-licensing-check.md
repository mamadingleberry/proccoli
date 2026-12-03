# Spike 16: Licensing check

Plan: [plan/spikes/spike-16-licensing-check.md](../../plan/spikes/spike-16-licensing-check.md)

*✅ Answered: nothing to fix.*

## Looked at

- `check_license.py` (the plugin's, 1.20.1): the project's license and its declarations, and copied code. No dependency manifest, as in [Spike 14](spike-14-licensing-check.md): Proccoli uses system packages only.
- By hand, the diff since v1.6.0: no new imports outside Proccoli and the standard library, no change under `packaging/`, and only a default changed in the settings schema.

## Findings

| What | License | Result | Why |
|---|---|---|---|
| Proccoli's own declarations | 0BSD | passed | `check_license.py`: nothing to fix |
| Copied code | none | passed | No copied folders |
| BlueZ's audio transport state (`MediaTransport1`) | GPL-2.0-or-later | fine | Read over D-Bus from a separate program, as the rest of the *Bluetooth* page is; never linked or copied |

This isn't legal advice; it's the plugin's check plus a reading of how each dependency is used.

## Answer

Nothing to fix. Release 1.7.0 can go ahead.

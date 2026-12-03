# Spike 18: Licensing check

Plan: [plan/spikes/spike-18-licensing-check.md](../../plan/spikes/spike-18-licensing-check.md)

*✅ Answered: nothing to fix.*

## Looked at

- `check_license.py` (the plugin's, 1.20.1): nothing to fix; no dependency manifest, as in [Spike 16](spike-16-licensing-check.md).
- By hand, the diff since v1.7.0: one import within Proccoli, nothing under `packaging/` or `data/`.

## Findings

| What | License | Result | Why |
|---|---|---|---|
| Proccoli's own declarations | 0BSD | passed | `check_license.py`: nothing to fix |
| New dependencies | none | passed | Bug 47 uses only Proccoli's own code |

This isn't legal advice; it's the plugin's check plus a reading of the diff.

## Answer

Nothing to fix. Release 1.7.1 can go ahead.

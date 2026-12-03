# Spike 15: Standards audit

Plan: [plan/spikes/spike-15-standards-audit.md](../../plan/spikes/spike-15-standards-audit.md)

*✅ Answered: nothing to fix.*

## Looked at

- `audit.py` (the plugin's, 1.20.1): two items since Spike 13, then the whole work log against the docs.
- By hand: the user guide's *Devices*, *The window* and *Preferences* pages, the one setting changed (`sidebar-grouped-kinds` gains `bluetooth`, tested and in Preferences), and the new documentation picture (the *Bluetooth device* scene in `DOC_SCENES`, used in the guide).

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| [Feature 80](../features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md) | Plan, design note, tests, work-log row, *Refactored* | passed | |
| Feature 80 | The user guide describes what's new | passed | Device entries, their page and the Preferences switch |
| Feature 80 | Settings documented | passed | The changed default is in the guide and the plan's *Found while doing it* |
| Feature 80 | Light refactoring | passed | The wiring went to `ui/bluetooth_devices.py`, keeping `window.py` under 600 lines |
| Spike 14 | Plan, design note, work-log row | passed | |
| The README | Says what Proccoli shows | passed | Bluetooth was already listed; device entries need no README task |

## Answer

Nothing to fix. The audit is clear for Release 1.7.0.

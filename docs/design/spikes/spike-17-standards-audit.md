# Spike 17: Standards audit

Plan: [plan/spikes/spike-17-standards-audit.md](../../plan/spikes/spike-17-standards-audit.md)

*✅ Answered: nothing to fix.*

## Looked at

- `audit.py` (the plugin's, 1.20.1): two items since Spike 15, then the whole work log against the docs.
- By hand: the user guide's *Devices* page (the *Bluetooth* entry's chart) and its Bluetooth device picture, which shows that chart.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| [Bug 47](../bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md) | Plan, design note, regression test, work-log row, *Refactored* | passed | The regression test failed before the fix |
| Bug 47 | The user guide describes what changed | passed | One sentence on *Devices*; the guide already promised the chart |
| Spike 16 | Plan, design note, work-log row | passed | |

## Answer

Nothing to fix. The audit is clear for Release 1.7.1.

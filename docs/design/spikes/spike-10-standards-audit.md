# Spike 10: Standards audit

Plan: [plan/spikes/spike-10-standards-audit.md](../../plan/spikes/spike-10-standards-audit.md)

*✅ Answered: one failure, fixed in the audit.*

## Looked at

- `audit.py` (the plugin's, 1.20.1): two items since v1.4.1, Feature 75 and Spike 9, then the whole work log against the docs.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Feature 75 | Plan, design note, tests, work-log row, *Refactored* | passed | |
| Spike 9 | Plan, design note, work-log row | passed | |
| The docs | Every done item without a release is on PLAN.md's *Unreleased* line | **failed, fixed** | The line still said "nothing yet" after Feature 75; the release names it now (v1.5.0's line) |

## Options

| Option | For | Against |
|---|---|---|
| *1 Fix in the audit (taken)* | One line, and the release waits on it | |
| 2 A Bug for it, released later | Tracked on its own | The release would go out with the plan out of step |

## Answer

Fixed in the audit, as for Spikes 7 and 8 (the user's earlier choice for audits before a release, 2026-11-30: "Fix, then release"). The audit is clear for Release 1.5.0.

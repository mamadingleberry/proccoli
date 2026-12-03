# Spike 13: Standards audit

Plan: [plan/spikes/spike-13-standards-audit.md](../../plan/spikes/spike-13-standards-audit.md)

*✅ Answered: four failures, fixed in the audit.*

## Looked at

- `audit.py` (the plugin's, 1.20.1): five items since Spike 10, then the whole work log against the docs.
- By hand: the README (`check_readme.py`'s order and what it lists), the user guide's index and its *Files and privacy* page, settings (no new keys: nothing under `data/` changed), the documentation pictures (the *Bluetooth* scene in `DOC_SCENES`, used in the guide), and `refactor_check.py` on the files Feature 77 touched.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Feature 76 | Plan, design note, tests, work-log row, *Refactored* | passed | |
| Feature 77 | Plan, design note, tests, work-log row, *Refactored* | passed | |
| Bug 46 | Plan, design note, regression test, work-log row, *Refactored* | passed | |
| Spikes 11, 12 | Plan, design note, work-log row | passed | |
| Features 76, 77 | PLAN.md lists done, unreleased Features in a *Built, not released yet* run | **failed, fixed** | They were on the *Built* line marked "(the next release)"; they have the run now, and the Releases index's Unreleased line names the page |
| Feature 76 | The README says what Proccoli shows | **failed, fixed** | Its two device lists left out Bluetooth |
| Feature 77 | The user guide's index describes each page | **failed, fixed** | The *Bluetooth* row predated the traffic and battery graphs |
| Feature 77 | *Files and privacy* says what the history keeps | **failed, fixed** | It didn't say Bluetooth batteries are kept by name, never by address |
| Feature 77 | Light refactoring | passed | Helpers split out; the four files over the limits were already over and are Features 78–79 |
| Features 76, 77 | Settings documented | not applicable | No new settings |

## Options

| Option | For | Against |
|---|---|---|
| *1 Fix in the audit (taken)* | A line each, all docs | |
| 2 A Bug for each | Tracked on their own | Four bugs for four sentences |

## Answer

Fixed in the audit, as for Spikes 7, 8 and 10 (the user's earlier choice for audits, 2026-11-30: "Fix, then release"). The audit is clear for Release 1.6.0.

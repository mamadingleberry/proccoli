# Spike 26: Standards audit

Plan: [plan/spikes/spike-26-standards-audit.md](../../plan/spikes/spike-26-standards-audit.md)

*✅ Answered (2026-12-04); in Unreleased.*

## Looked at

- `audit.py check` (the plugin's, 1.45.0): the two items finished since [Spike 23](spike-23-standards-audit.md), Feature 84 and Spike 25, and the whole work log against the docs.
- `context_audit.py` on what every session reads.
- `refactor_check.py` on the files Feature 84 touched (`d3c07c6~1..d72bddf`), and each item's commits against the *Finishing checklist*.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Feature 84 | Docs, tests and log (`audit.py`) | passed | Plan and design note, the *Project overview window* line, the *Refactored* answer |
| Feature 84 | The library used for what it has | passed | The whole Feature moves Proccoli's charts and toolbar onto `mamadingleberry_app` |
| Feature 84 | The three docs in step | passed | `PLAN.md`, the architecture's package layout; the user guide and README not applicable (nothing users see changed; the screenshots compared alike) |
| Feature 84 | Settings documented | not applicable | No settings key added |
| Feature 84 | Light refactoring | passed | `refactor_check.py`: the long `OverviewPage` and `StackSidebar` constructors are Feature 79's F79.3, and `test_ui_pages.py`'s size and the UI tests' alike setup Feature 78's; Feature 84 made none of them larger |
| Spike 25 | Docs and log (`audit.py`) | passed | Plan, design note, its answer linking Features 86–89 |
| Spike 25 | Its plan's status line in the standard form | **failed, fixed** | `*✅ Answered (2026-12-03):* the user…` closed the emphasis early; now one emphasis |
| Spike 25 | Its `PLAN.md` line on the *Answered* line | **failed, fixed** | It was still under *Open spikes*; moved to *Answered* |
| Spike 25 | Listed in the unreleased notes' *Spikes* | **failed, fixed** | Added, as Spikes 19–23 are |
| The upgrade to 1.45.0 | PLAN.md's test counts | **failed, fixed** | Its two new tests left *Current state* at 1388 and 1053; now 1390 and 1055 |
| The work log | Agrees with PLAN.md, DESIGN.md, DONE.md and the release notes | passed | `audit.py`'s cross-check; it doesn't read where an answered Spike's line sits, nor a done Spike's status line, which is why the three above got past it |
| Context | Each item within its budget | passed | `context_audit.py`; the largest, `docs/PLAN.md`, is 22.8 KB of 40 |

## Answer

The three slips in Spike 25's index lines and the stale test counts fixed in the audit; nothing else to do. The cross-check's two blind spots are the plugin's to close (said to the user).

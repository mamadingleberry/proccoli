# Spike 13: Standards audit

Design note: [design/spikes/spike-13-standards-audit.md](../../design/spikes/spike-13-standards-audit.md)

*✅ Answered: four failures, fixed in the audit.*

**Question (2026-12-02):** is the work since the last audit (Spike 10) up to the standards? The ending offered one: five items finished since.

**Unblocks:** Release 1.6.0 (`audit.at_release`).

## Steps

| Step | Look at | How |
|---|---|---|
| A13.1 ✅ | The items finished since Spike 10 (Features 76 and 77, Bug 46, Spikes 11 and 12) | `audit.py`: notes, status lines, tests, the work-log rows, *Refactored* |
| A13.2 ✅ | The whole work log against PLAN.md, DESIGN.md and the release notes | `audit.py`'s cross-check |
| A13.3 ✅ | The README, the user guide's index and privacy page, settings, screenshots | Read against each item's change |

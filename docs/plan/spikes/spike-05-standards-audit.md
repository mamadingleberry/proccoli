# Spike 5: Standards audit

Design note: [design/spikes/spike-05-standards-audit.md](../../design/spikes/spike-05-standards-audit.md)

*✅ Answered: every failure fixed in the audit.*

**Question (2026-11-30):** "Run a standards audit" (due: no audit had been done, and Release 1.3.0 needs one).

**Unblocks:** Release 1.3.0, and how to settle what the audit found.

## Steps

| Step | Look at | How |
|---|---|---|
| I5.1 | The items finished since v1.2.0 (Feature 74) | `audit.py`: notes, status lines, tests, the work-log row, *Refactored* |
| I5.2 | The whole work log against PLAN.md, DESIGN.md and the release notes | `audit.py`'s cross-check |
| I5.3 | Feature 74's change against every skill's rules | Read commit `cd31388`; `refactor_check.py` on the files it touched |
| I5.4 | Older design notes that describe Lightweight Mode | `grep` `docs/design/` |

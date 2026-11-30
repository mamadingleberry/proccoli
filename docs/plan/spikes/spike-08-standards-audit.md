# Spike 8: Standards audit

Design note: [design/spikes/spike-08-standards-audit.md](../../design/spikes/spike-08-standards-audit.md)

*✅ Answered: one failure, fixed in the audit.*

**Question (2026-11-30):** is the work since v1.4.0 up to the standards? Release 1.4.1 needs an audit (`audit.at_release`: the release check refused it).

**Unblocks:** Release 1.4.1.

## Steps

| Step | Look at | How |
|---|---|---|
| I8.1 | The item finished since v1.4.0 (Bug 45) | `audit.py`: notes, status lines, tests, the work-log row, *Refactored* |
| I8.2 | The whole work log against PLAN.md, DESIGN.md and the release notes | `audit.py`'s cross-check |
| I8.3 | The change against every skill's rules | Commit `330cbd7`; `refactor_check.py` on the files it touched |

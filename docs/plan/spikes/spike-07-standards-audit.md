# Spike 7: Standards audit

Design note: [design/spikes/spike-07-standards-audit.md](../../design/spikes/spike-07-standards-audit.md)

*✅ Answered: every failure fixed in the audit.*

**Question (2026-11-30):** is the work since v1.3.0 up to the standards? Release 1.4.0 needs an audit (`audit.at_release`: the release check refused it).

**Unblocks:** Release 1.4.0.

## Steps

| Step | Look at | How |
|---|---|---|
| I7.1 | The items finished since v1.3.0 (Feature 16, Bug 44) | `audit.py`: notes, status lines, tests, the work-log row, *Refactored* |
| I7.2 | The whole work log against PLAN.md, DESIGN.md and the release notes | `audit.py`'s cross-check (plugin 1.16.0) |
| I7.3 | Each item's change against every skill's rules | Commits `36fb0da`, `241df28`, `fcaa852`; `refactor_check.py` on the files they touched |

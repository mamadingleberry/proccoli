# Spike 23: Standards audit

Design note: [design/spikes/spike-23-standards-audit.md](../../design/spikes/spike-23-standards-audit.md)

*✅ Answered (2026-12-03): two stale test-file names, fixed in the audit.*

**Question (2026-12-03):** Spike 21 finishing made a standards audit due, and the user chose *Run a standards audit*. Are the items finished since Spike 19 up to the standards?

**Unblocks:** the audit reminder, before the migration's M4.

## Steps

| Step | Look at | How |
|---|---|---|
| A23.1 ✅ | The items finished since Spike 19: Features 82 and 83, Bugs 48 and 49, Spike 21 | `audit.py check` |
| A23.2 ✅ | The whole work log against PLAN.md, DESIGN.md, DONE.md and the release notes | `audit.py`'s cross-check |
| A23.3 ✅ | What every session reads | `context_audit.py` |

# Spike 26: Standards audit

Design note: [design/spikes/spike-26-standards-audit.md](../../design/spikes/spike-26-standards-audit.md)

*✅ Answered (2026-12-04); in Unreleased.*

**Question (2026-12-04):** Spike 25 finishing made a standards audit due, and the user chose *Run a standards audit*. Are the items finished since Spike 23 up to the standards?

**Unblocks:** the audit reminder, and the v1.8.0 release (which needs an audit since v1.7.1).

## Steps

| Step | Look at | How |
|---|---|---|
| A26.1 | The items finished since Spike 23 | `audit.py check` |
| A26.2 | The whole work log against PLAN.md, DESIGN.md, DONE.md and the release notes | `audit.py`'s cross-check |
| A26.3 | What every session reads | `context_audit.py` |
| A26.4 | Each item's change against the skills' rules and the finishing checklist | its commits, `refactor_check.py` on the files touched |

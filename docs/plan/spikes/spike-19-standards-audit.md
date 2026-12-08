# Spike 19: Standards audit

Design note: [design/spikes/spike-19-standards-audit.md](../../design/spikes/spike-19-standards-audit.md)

*✅ Answered (2026-12-03): nothing to fix.*

**Question (2026-12-03):** the upgrade to the software-engineering plugin 1.40.0-dev changed `docs/project-engineer.yml`, which makes an audit due. Is that change, and the project around it, up to the standards?

**Unblocks:** the audit reminder (`audit.on_change`).

## Steps

| Step | Look at | How |
|---|---|---|
| A19.1 ✅ | The items finished since Spike 17 (none) | `audit.py` |
| A19.2 ✅ | The whole work log against PLAN.md, DESIGN.md, DONE.md and the release notes | `audit.py`'s cross-check |
| A19.3 ✅ | The upgrade's change: the settings file, the work-log test, the Makefile, CLAUDE.md, the CI workflow | Read against the standards; `refactor_check.py` on the files touched; `context_audit.py` |

# Spike 6: Security review

Design note: [design/spikes/spike-06-security-review.md](../../design/spikes/spike-06-security-review.md)

*✅ Answered: fix S1 before 1.3.0 (Bug 43, fixed).*

**Question (2026-11-30):** "Run a security review" (due: none since Spike 2, before v0.10.0).

**Unblocks:** which findings become Bugs.

## Steps

| Step | Look at | How |
|---|---|---|
| I6.1 | The code changed since v0.10.0 (47 files in `src/`, `packaging/`, `data/`) | Read the diffs of what writes files, runs programs, or talks on a bus |
| I6.2 | Dependencies | System packages only (no `requirements` file); `pip-audit` doesn't apply |
| I6.3 | The forge's alerts | `gh api` Dependabot, code scanning, secret scanning; `check_forge.py` |
| I6.4 | Privacy and secrets | `check_privacy.py`; GitHub's secret scanning |

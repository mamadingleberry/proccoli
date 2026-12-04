# Spike 20: Security review

Design note: [design/spikes/spike-20-security-review.md](../../design/spikes/spike-20-security-review.md)

*✅ Answered (2026-12-03): two Bugs, fixed.*

**Question (2026-12-03):** a security review is due (16 items finished since Spike 6). Is the work since v1.3.0 safe?

**Unblocks:** the security reminder (`security.review_every`); the next release.

## Steps

| Step | Look at | How |
|---|---|---|
| I20.1 ✅ | The code from v1.3.0 to `a147c11` in `src/`, `packaging/`, `data/` and `.github/` (34 commits) | A review in the manner of `senior-security`, then each finding checked against the code by hand |
| I20.2 ✅ | Dependencies | The system's Python, GTK and libadwaita packages only; nothing for `pip-audit` |
| I20.3 ✅ | GitHub's alerts and settings | `gh api …/dependabot|code-scanning|secret-scanning/alerts`; `check_forge.py` |
| I20.4 ✅ | Privacy and secrets | `check_privacy.py`; GitHub's secret scanning covers the history |

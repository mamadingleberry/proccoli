# Spike 5: Standards audit

Plan: [plan/spikes/spike-05-standards-audit.md](../../plan/spikes/spike-05-standards-audit.md)

*✅ Answered: every failure fixed in the audit.*

## Looked at

- `audit.py` (the plugin's, 1.15.1): one item since v1.2.0, Feature 74, then the whole work log against the docs.
- Feature 74's commit `cd31388`, and `refactor_check.py` on the Python files it touched.
- `docs/design/` for statements about Lightweight Mode that Feature 74 made out of date.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Feature 74 | Plan and design note, written first | passed | Both exist, with the decisions, before the code |
| Feature 74 | Status lines agree with the log | passed | *Built; in Unreleased* in both notes and the row |
| Feature 74 | Tests for the new behavior | passed | `test_profile`, `test_ui_lightweight` (three new tests), `make check` 1555 |
| Feature 74 | Work-log row complete | passed | Cost and complexity recorded |
| Feature 74 | *Refactored* answer in Notes | **failed, fixed** | Missing; added: none, the touched long functions predate it |
| Feature 74 | Light refactoring | not applicable | `refactor_check.py` flags six long functions (`preferences.py`, `overview.py`, `sidebar.py`, `shoot.py`); the change added a line or argument to each, so they're left for a refactoring Feature |
| Feature 74 | The three docs in step | passed | User guide page, README, Overview design section, PLAN.md, Unreleased |
| Feature 74 | Older design notes current | **failed, fixed** | Features 1 and 8's notes said the sidebar was pinned to *Icons Only*; each now says what Feature 74 changed |
| Feature 74 | Settings documented, `UPGRADING.md` | not applicable | No new setting; no change to what a project holds |
| Feature 74 | Pictures | passed | `lightweight-processes` replaces two scenes; the guide uses it |
| Features 6, 24 | A line in DESIGN.md | **failed, fixed** | Both were built before design notes existed (v0.3.0, v0.6.0); each now has a short note saying how it works now, and its line |

## Options

| Option | For | Against |
|---|---|---|
| *1 (recommended)* Fix in the audit: a short design note for Features 6 and 24 that says how each works now, and their DESIGN.md lines | Trivial, docs only; the cross-check passes and stays quiet | Two small notes written after the fact |
| 2 A Bug for them | Tracked on its own | More process than the fix |

## Answer

The user, 2026-11-30: "Fix, then release". The notes for [Feature 6](../features/feature-06-update-interval-instead-of-refresh-speed.md) and [Feature 24](../features/feature-24-docs-as-indexes-with-one-file.md) were written in the audit. With the security review's Bug 43 fixed too, the audit is clear for Release 1.3.0.

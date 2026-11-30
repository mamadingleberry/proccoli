# Spike 7: Standards audit

Plan: [plan/spikes/spike-07-standards-audit.md](../../plan/spikes/spike-07-standards-audit.md)

*✅ Answered: every failure fixed in the audit.*

## Looked at

- `audit.py` (the plugin's, 1.16.0): two items since v1.3.0, Feature 16 and Bug 44, then the whole work log against the docs.
- Feature 16's commits `36fb0da` and `241df28`, Bug 44's `fcaa852`, and `refactor_check.py` on the Python files they touched.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Feature 16 | Plan and design note, written first | passed | Both settled with the user on 2026-11-28, before the code |
| Feature 16 | Status lines agree with the log | passed | |
| Feature 16 | Tests for the new behavior | passed | `test_web` (the gate, the API, the server), `test_ui_dialogs` (*Open in Browser*) |
| Feature 16 | Work-log row complete, *Refactored* answer | passed | `run_web()` split |
| Feature 16 | The three docs in step | passed | A guide page (*In a browser*), the README, `DESIGN_API.md`, `DESIGN_SECURITY.md`, `DESIGN_UML.md`, runtime flow, the man page |
| Feature 16 | Light refactoring | not applicable | `app.py`'s `do_startup()` (75 lines) was that long before; the change added one action line |
| Feature 16 | Pictures | passed | `browser-dashboard` from the real server and headless Firefox |
| Bug 44 | Regression test, red then green | passed | `test_a_test_build_leaves_dist_alone` failed without the fix, passed with it, failed again with it reverted |
| Bug 44 | Notes, row, *Refactored* | passed | |
| Bug 44 | Light refactoring | not applicable | `tests/test_packaging.py` was 700 lines before (limit 600); the change added 17 |
| The docs | PLAN.md's feature lines carry no marks (DESIGN.md's alone) | **failed, fixed** | 14 lines (Features 17, 43–53, 71, 73) start with 💡 or 🚧: a rule added in plugin 1.16.0 |
| The docs | Feature 44's mark agrees with the log | **failed, fixed** | DESIGN.md said 💡; it's in progress: 🚧 |
| The docs | Every mark in a legend | **failed, fixed** | Feature 69's ✖ (cancelled) isn't in the *Features' design notes* legend |
| The docs | Each overview has its template's sections | **failed, fixed** | `DESIGN_DB.md` has no *Migrations*, `DESIGN_SECURITY.md` no *Attackers*, `DESIGN_SYSTEM.md` no *Color tokens* (the content is there under other headings) |

## Options

| Option | For | Against |
|---|---|---|
| *1 (recommended)* Fix in the audit: drop PLAN.md's marks, add ✖ to the legend, name the three sections as the templates do | Docs only, about ten minutes; the cross-check passes and the release goes ahead | None to speak of |
| 2 A Bug for the docs' failures, released later | Tracked on its own | The release check still refuses 1.4.0 while the audit's cross-check fails |

## Answer

The user, 2026-11-30: "Fix, then release". PLAN.md's 14 feature lines lost their marks, the *Features' design notes* legend gained ✖ dropped, and the three overviews' sections are now *Versions, permissions and migrations*, *Attackers and what they could try* and *Color tokens*. The cross-check passes; the audit is clear for Release 1.4.0.

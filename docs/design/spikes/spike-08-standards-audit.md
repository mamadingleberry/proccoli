# Spike 8: Standards audit

Plan: [plan/spikes/spike-08-standards-audit.md](../../plan/spikes/spike-08-standards-audit.md)

*✅ Answered: one failure, fixed in the audit.*

## Looked at

- `audit.py` (the plugin's, 1.16.0): one item since v1.4.0, Bug 45, then the whole work log against the docs.
- Bug 45's commit `330cbd7`, and `refactor_check.py` on the Python files it touched.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Bug 45 | Plan and design note, written first | passed | Written and logged before the code |
| Bug 45 | Regression test, red then green | passed | `test_url_starts_the_browser_view` failed with the old `web/` code, passes with the fix |
| Bug 45 | Notes, status lines, work-log row | passed | |
| Bug 45 | *Refactored* answer in the work log | **failed, fixed** | The row had no Notes; it now says what was tidied |
| Bug 45 | Light refactoring | **failed, fixed** | The fix grew `metrics.main()` from under 60 lines to 63; `--url`'s printing moved into `web/run.print_url`, with its own test |
| Bug 45 | The docs in step | passed | *In a browser*, *The terminal*, `DESIGN_API.md`, Feature 16's design note, the man page |
| The docs | The work log against PLAN.md, DESIGN.md and the release notes | passed | |

## Options

| Option | For | Against |
|---|---|---|
| *1 Fix in the audit (taken)* | Small, and the release waits on it | |
| 2 A Bug for the failures, released later | Tracked on its own | `main()` over the limit ships in 1.4.1 |

## Answer

Fixed in the audit, as for Spike 7 (the user's earlier choice for audits before a release, 2026-11-30: "Fix, then release"). The audit is clear for Release 1.4.1.

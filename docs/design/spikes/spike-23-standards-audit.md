# Spike 23: Standards audit

Plan: [plan/spikes/spike-23-standards-audit.md](../../plan/spikes/spike-23-standards-audit.md)

*✅ Answered (2026-12-03): two stale test-file names, fixed in the audit.*

## Looked at

- `audit.py check` (the plugin's, 1.40.0-dev): the five items finished since [Spike 19](spike-19-standards-audit.md), and the whole work log against the docs.
- `context_audit.py` on what every session reads.
- Spike 21's `refactor_check.py --audit`, run the same day, for the limits.

## Findings

| Item | Standard | Result | Why |
|---|---|---|---|
| Feature 82 | The tests its plan names exist | **failed, fixed** | Its *Found* note named `tests/test_connections.py`, which went to the library with the module; the note now names it as the library's |
| Feature 83 | The same | **failed, fixed** | Its notes named `tests/test_compat.py` and `tests/test_palette.py`, both gone to the library; they now name them as the library's, and `new_theme()` where it lives since Spike 21 |
| Bugs 48 and 49, Spike 21 | Each item's docs, tests and log | passed | `audit.py` |
| The work log | Agrees with PLAN.md, DESIGN.md, DONE.md and the release notes | passed | `audit.py`'s cross-check |
| Context | Each item within its budget | passed | `context_audit.py`; `docs/PLAN.md` is the largest, 20.8 KB of its budget |
| Light refactoring | The files touched within the limits | passed | Spike 21 brought `ui/window.py` back under 600 |

## Answer

The two stale names fixed in the audit; nothing else to do.

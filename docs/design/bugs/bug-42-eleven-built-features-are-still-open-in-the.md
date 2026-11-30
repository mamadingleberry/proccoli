# Bug 42: Eleven built Features are still open in the work log

Plan: [plan/bugs/bug-42-eleven-built-features-are-still-open-in-the.md](../../plan/bugs/bug-42-eleven-built-features-are-still-open-in-the.md)

*Fixed; in Unreleased.*

### Cause

*Proven.* When `docs/work-log.csv` was first filled in from the plan
files, Features 1–4, 8–10 and 12–15 got status `open` and no release.
Their plan files are older than the current statuses and say
*Done as vX.Y.Z* rather than *✅ Built; in vX.Y.Z*. Nothing compared the
log with the plan files: `work_log.py check` checks only the file's own
form (the plugin's Bug 19). So `ending.py next` offered *Build Feature 1*
and *Build Feature 2*.

### Fix

- Set each of the eleven rows to `done` with the release its plan file
  names (`work_log.py set`); the time, tokens and complexity stay empty,
  since they were never measured.
- `tests/test_work_log.py`: `test_each_row_agrees_with_its_plan_files_status`
  reads each row's plan file's status line (*✅ Built*, *Fixed* or
  *Done* → `done`, with the release it names; *Cancelled* → `cancelled`;
  anything else → not done) and names each row that disagrees.
- The plan files keep their *Done as* wording: it's history, and the
  test accepts it.

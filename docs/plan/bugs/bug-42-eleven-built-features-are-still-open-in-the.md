# Bug 42: Eleven built Features are still open in the work log

Design note: [design/bugs/bug-42-eleven-built-features-are-still-open-in-the.md](../../design/bugs/bug-42-eleven-built-features-are-still-open-in-the.md)

*Fixed; in Unreleased.*

**Seen (2026-11-30):** the plugin's `ending.py next` offered "Build Feature 1" and "Build Feature 2", built in v0.3.0. Eleven Features (1, 2, 3, 4, 8, 9, 10, 12, 13, 14, 15) were `open` with no release in `docs/work-log.csv`, though `docs/PLAN.md` and their plan files said built. The user asked for it to be fixed as a Bug.

**Cause:** *proven* (design note): the rows were filled in as `open` from older plan files that say *Done as vX.Y.Z*, and nothing compared the log with the plan files.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B42.1 | A test that each row's status and release agree with its plan file's status line | test_each_row_agrees_with_its_plan_files_status (red on the eleven rows) |
| B42.2 | The eleven rows set to `done` with their plan files' releases | the same test, green |

## Found while doing it

- Twenty other rows (Features 42, 54, 56–65 and 71; Bugs 30–34; Spikes 1, 2 and 4) have no *Plan* link, so the test can't check them; their statuses agree with `docs/PLAN.md` today. The plugin's Bug 19 covers checking this in `work_log.py`.
- `work_log.py set` can't set a completion date, so the eleven rows' *Completed* (their release's tag day) was written with the script's own reader and writer.

## Regression test

`tests/test_work_log.py`: `test_each_row_agrees_with_its_plan_files_status`. Red on the eleven rows before the fix (11 failures, `'open' != 'done'`); green after; red again (11 failures) with the old log put back; green once more with the fix restored.

**Cost:** 1.5 min; 11 model calls; 7,016 output tokens, 13,827 new input tokens, 1,620,966 cached input tokens re-read; ~$0.53 at API prices

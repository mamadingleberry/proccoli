# Feature 54: A work-log analysis tool

Design note: [design/features/feature-54-a-work-log-analysis-tool.md](../../design/features/feature-54-a-work-log-analysis-tool.md)

*✅ Built; in v0.9.0.*

**Asked for (2026-11-29):** "I want an easy to use tool, not associated
with proccoli but in this repo, that's a basic work-log.csv analysis tool
in Python. Feel free to copy/paste current code from proccoli-gui to
build it."

**Goal:** read [work-log.csv](../../work-log.csv) at a glance: what's done
and open, what each release held and cost, how time and cost grow with
complexity, and a searchable list of every item.

**Decisions (made while building):**

- In `tools/worklog/`, outside `src/proccoli`, so it's in neither install
  and imports nothing from Proccoli; `format_duration`, `nice_ceiling` and
  two GNOME palette colors were copied in, as offered.
- A GTK 4 / libadwaita window (the same stack as Proccoli, so nothing new
  to install) and a `--text` report for terminals; without a display it
  prints the report.
- Averages count only measured rows: the rows filled in from git history
  have no time or cost.

**Changed (2026-11-29):** "update the appropriate Claude skill with the
work-log code, this should be generic". The tool moved from
`tools/worklog/` into the `software-project` skill, beside `work_log.py`:
`scripts/work_log_report.py` (the analysis and the command line) and
`scripts/work_log_window.py` (the window). It finds `docs/work-log.csv`
from the current folder upwards, so it works in any project that keeps
the log, and names no project. `software-design`'s *The work log* says
how to use it; `make worklog` runs it here.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F54.1 | `tools/worklog/worklog_analysis.py` *(moved by F54.4)*: `load`, `summarize`, `by_release` (version order), `by_complexity`, `by_day`, `still_open`, `matches`, `text_report` | `AnalysisTest` in `tests/test_worklog_tool.py` (no display) |
| F54.2 | `tools/worklog/worklog_window.py`: *Overview*, *Releases* (a bar chart and rows), *Items* (search, kind and status filters); *Reload*, *Open…* | `WindowTest` (headless display); looked at on a real display |
| F54.3 | `tools/worklog/__main__.py` *(moved by F54.4)*, `make worklog`, `make worklog-text`, `tools/worklog/README.md`, CLAUDE.md's commands | `test_command_line_text` |
| F54.4 | Into the `software-project` skill: `scripts/work_log_report.py` (analysis and `main`), `scripts/work_log_window.py`; the log found from the working folder; no project names; `software-design` and `software-project` say how to use it; `tools/worklog/` removed | `tests/test_work_log_report.py` (renamed): finds the log from a subfolder, reports none in an empty one; the window tests |

## Found while doing it

The first report showed two things in the log itself, left as they are
for the user to decide:

- Features built before the work log existed (1–15 and others) were
  filled in from git history with the status `open`, although
  [PLAN.md](../../PLAN.md) lists them as built; so the tool counts 28 open
  features where about 17 are really open.
- A row waits for input with no number: "ARM support, primarily
  Raspberry Pi devices and OS" (logged 2026-11-28), which
  [Feature 50](feature-50-arm-and-other-non-pci-hardware.md) overlaps.

**Cost:** 9.8 min; 20 model calls; 32,576 output tokens, 38,913 new input tokens, 6,011,295 cached input tokens re-read; ~$2.17 at API prices (both stages: built, then moved into the skill).

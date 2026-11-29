# Feature 54: A work-log analysis tool

Plan: [plan/features/feature-54-a-work-log-analysis-tool.md](../../plan/features/feature-54-a-work-log-analysis-tool.md)

*Built.* Part of the `software-project` skill, beside `work_log.py`:
`scripts/work_log_report.py` and `work_log_window.py`, with a how-to
guide, `scripts/WORK_LOG_REPORT.md`; documented in `software-design`'s
*The work log*. The skill now lives in the `software-engineering` plugin
([Feature 55](feature-55-engineering-skills-in-their-own-repository.md)).
Generic: it finds `docs/work-log.csv` from the working folder upwards and
names no project; not part of Proccoli, not installed, importing nothing
from `src/proccoli`. (First built in `tools/worklog/`, then moved.)

```mermaid
flowchart LR
    CSV[("docs/work-log.csv")] --> A["work_log_report.py<br/>(standard library only)"]
    A -->|"--text, or no display"| T["text report"]
    A --> W["work_log_window.py<br/>(GTK 4, libadwaita)"]
    W --> O["Overview: tiles, not done"]
    W --> R["Releases: BarChart, rows"]
    W --> I["Items: search, filters"]
```

## Decision: in the skill that keeps the log

**Status:** accepted (2026-11-29); replaces the decision below.

**Context:** asked to "update the appropriate Claude skill with the
work-log code, this should be generic". `software-project` already holds
`work_log.py`, which writes the log.

**Decision:** the report lives beside it, finds the log from the working
folder, and names no project; any project with the skill can read its log.

## Decision (first): a standalone tool beside the code, on the same stack

**Status:** superseded (2026-11-29) by the decision above.

**Context:** asked for a tool "not associated with proccoli but in this
repo", free to copy Proccoli's code.

**Decision:** `tools/worklog/`, copying the few helpers it needs rather
than importing them, with the analysis display-free and the window on
GTK 4 / libadwaita.

| Option | For | Against |
|---|---|---|
| **Standalone, copied helpers** | Can't break or be broken by Proccoli's changes; nothing to install | A few functions copied |
| Import from `src/proccoli` | No copies | Tied to Proccoli's internals and its install split |
| A spreadsheet or a web page | No code | Not "easy to use" from the repository; no filters without setup |

**Consequences:** its tests (`tests/test_work_log_report.py`) moved with
the skill to the plugin's repository (Feature 55).

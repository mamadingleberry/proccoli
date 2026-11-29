# 13. Features, Bugs and Releases

How work on Proccoli is tracked (Feature 26). The rules (which files,
what they hold, their statuses, which index line changes when) are in the
`software-design` skill's *Tracking work* section (in the
`software-engineering` plugin, `../mamadingleberry-claude-skills`) and
only there; releases are
cut as the `software-project` skill says. This section is the picture.

```mermaid
erDiagram
    RELEASE ||--o{ FEATURE : ships
    RELEASE ||--o{ BUG : fixes
    RELEASE ||--o{ ARCHIVED_MILESTONE : "shipped (history)"
    FEATURE ||--o| FEATURE_DESIGN : "design note"
    BUG ||--o| BUG_DESIGN : "design note"
    FEATURE ||--|| WORK_LOG_ROW : "dates, complexity, cost"
    BUG ||--|| WORK_LOG_ROW : "dates, complexity, cost"
```

Every Feature and Bug also has a row in [work-log.csv](../work-log.csv)
(Feature 41): when it was asked for and finished, its release, its
complexity, and its time, tokens and estimated cost. `work_log.py` writes
it; the design index's lists link to it.

# Feature 41: A work log of every Feature and Bug

Design note: [design/features/feature-41-a-work-log.md](../../design/features/feature-41-a-work-log.md)

*✅ Built; in v0.8.0.*

**Asked:** "Create a CSV (or other format, perhaps a db used by the agent
whenever interacting with the project --> must be github
committable/recommended to make public) that tracks Bug/Feature
Description, Date Logged, Date Completed Token Usage, Cost ($)
(subscription session to $ estimates should be used where applicable),
Complexity (use a scale Very Easy, Easy, Moderate, Complex, Very Complex,
Astronomical), and other potential useful measures. Update the Claude
Skill `software-design` with these details and needing to update the
database whenever work is done or Bugs/Features are requested but not yet
implemented. Make DESIGN.md a simple bullet point list with hyperlinks and
a reference to the local data file at the start of the main subsection."

**Done:**

| Step | Done | Test |
|---|---|---|
| F41.1 | `usage.py` prices each call at the API's list prices for its model (cache writes by time to live) and reports `~$X at API prices` | `test_a_call_is_priced_by_its_model`, `test_one_hour_cache_writes_cost_more`, `test_an_unknown_model_uses_the_default_prices`, `test_the_report_line` |
| F41.2 | `work_log.py`: `add`, `set`, `done` (adds the session's usage; stages add up), `check` | `WorkLogTest` in `tests/test_work_log.py` |
| F41.3 | `docs/work-log.csv` backfilled from the plan files, DESIGN.md's old tables and git history (65 numbered rows and the two waiting for input) | `test_the_repository_log_is_well_formed`, `test_every_feature_and_bug_has_a_row` |
| F41.4 | DESIGN.md's feature and bug tables become linked bullet lists, each opening with a link to the log | `test_the_design_index_points_at_the_log` |
| F41.5 | `software-design`: *Tracking work* and *Time and tokens spent* rewritten around the log; *The work log* section (columns, complexity scale, commands); `software-project` names the script | — |

**Cost:** 6.8 min; 23 model calls; 31,761 output tokens, 94,387 new input tokens, 3,807,301 cached input tokens re-read; ~$1.87 at API prices.

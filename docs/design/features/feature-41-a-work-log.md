# Feature 41: A work log of every Feature and Bug

Plan: [plan/features/feature-41-a-work-log.md](../../plan/features/feature-41-a-work-log.md)

*Built.*

[`docs/work-log.csv`](../../work-log.csv) has one row per Feature and Bug,
from the moment it's asked for to the moment it's done. `docs/DESIGN.md`'s
feature and bug sections are plain linked lists that point to it; the
numbers live in the log, not in the index.

## Columns

| Column | Holds |
|---|---|
| Kind, No | `Feature` or `Bug`, and its number; no number while it waits for the user's input |
| Title | Its title, as its design note says |
| Status | `needs-input`, `open`, `in-progress`, `done` |
| Logged (UTC), Completed (UTC) | `YYYY-MM-DDTHH:MM:SSZ`; older work has the day only (from git history and the release date) |
| Release | `vX.Y.Z` or `Unreleased` |
| Complexity | Very Easy, Easy, Moderate, Complex, Very Complex, Astronomical (scale below) |
| Steps | Rows in its plan's step table |
| Minutes, Model Calls, Output Tokens, New Input Tokens, Cached Input Tokens | From `usage.py`; work in stages adds up |
| Cost (USD, API estimate) | What the calls would have cost at the Claude API's list prices |
| Models | The model IDs that did the work |
| Plan, Design | Paths of its two files, relative to `docs/` |
| Notes | How a value was found when it wasn't measured (estimates, dates from git) |

**Complexity scale**, judged when the work is done:

| Level | Roughly |
|---|---|
| Very Easy | A line or two; minutes |
| Easy | One file and its test |
| Moderate | A few files across a layer; a design note |
| Complex | Several layers, new tests and docs; a decision recorded |
| Very Complex | A new component or a cross-layer change, in several steps |
| Astronomical | Spread over several releases or sessions (a program split) |

## Flow

```mermaid
flowchart LR
    Ask["Asked for<br/>(Requires Human Input or a number)"] -- "work_log.py add" --> Row["a row: needs-input / open"]
    Row -- "work_log.py set --status in-progress" --> Work["in-progress"]
    Work -- "work_log.py done --since T --complexity …" --> Done["done: dates, release,<br/>time, tokens, $ from usage.py"]
    Done --> Index["DESIGN.md: ✅ on its bullet"]
```

## Decisions

### The file's format

**Context:** the log is committed and public on GitHub, read by people and
written by Claude sessions after each piece of work. It must diff cleanly
and hold nothing private.

| Option | How | For | Against |
|---|---|---|---|
| CSV | `docs/work-log.csv`, a header row, UTF-8, units in column names | GitHub renders it as a searchable table; line-by-line diffs; opens in any spreadsheet; the project's data standard for files people read | No types; lists (models) packed into one cell |
| JSON Lines | One record per line | Typed, nested | No table view on GitHub; noisier diffs |
| SQLite | A database in the repository | Queries | Binary: no diffs, merge conflicts can't be resolved by hand |

**Decision:** CSV, written only by `work_log.py` so its order and quoting
stay stable (a test checks the file is exactly what the script writes).

### Cost in dollars

**Context:** the work runs on a subscription, which isn't billed per token,
but a dollar figure shows the relative size of each piece of work.

**Decision:** `usage.py` prices each call at the Claude API's list prices
for its model (input, output, cache reads, and cache writes by their time
to live), checked 2026-11 and kept in the script. Older rows, measured
before costs were tracked in dollars, are estimated from their *Cost* line
at Claude Opus 5.5's prices with every new input token counted as a
1-hour cache write (the most it could be), and say so in *Notes*.
**Trade-offs:** list prices change; the table in `usage.py` is updated
when they do, and old rows keep the prices of their day.

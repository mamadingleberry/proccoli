---
name: software-design
description: Design standards on top of the engineering-skills plugin's senior-architect, straight to the point - docs layout, decisions, Mermaid-only UML, database and data-file standards, light vs heavy refactors, tracking Features, Releases and Bugs, logging, UTC times, memory and CPU, and the end-of-response report. Use with every code change (via software-project) and whenever designing, documenting or refactoring.
---

# Software design standards

**The general practice comes from the `engineering-skills` plugin:**
`senior-architect` (architecture patterns, monolith vs services,
dependency analysis), `code-reviewer` (reviews), and the domain skills
(`senior-backend`, `senior-data-engineer`...) when a project has that
part. This skill adds what they don't say, and **wins where they
differ**: decisions live in design notes (not separate ADRs), diagrams
are Mermaid only, and the database choice follows *Data and databases*
below.

## Documentation layout

- `docs/DESIGN.md` (how it's built) and `docs/PLAN.md` (what's planned,
  built and released) are **short indexes**: one line per topic, no
  detail. Each topic is its own file in `docs/design/` or `docs/plan/`,
  named after its number so it opens without the index.
- `docs/design/DESIGN_UML.md` and `docs/design/DESIGN_DB.md` are the
  standing overviews; keep them current with every change that touches
  what they show.
- **The standing design sections drift unless checked.** With every
  request, ask whether it changes:
  - the **direction** (a new goal, a non-goal dropped or added, a
    future direction): update *Goals and non-goals*;
  - a **technology choice** (a library, a store, a protocol, a platform
    floor): update *Technology decisions*;
  - the **shape** (a program, layer, package or how they talk): update
    the architecture overview, the runtime flow and `DESIGN_UML.md`;
  - an **open question** (asked, answered or newly raised): update *Open
    decisions*.
  Say in the response's summary which of them were updated, or that none
  needed to be. A request that only touches a feature still counts: a
  feature can settle an open decision or retire a non-goal.
- Provenance in the design cites the **Feature or Bug** that brought a
  behaviour (stable numbers), or the **release** for work from before
  features were tracked; never archived planning units such as
  milestones. Describe the design as it is now; history of how it got
  there belongs in the plan files.
- Read the index, then only the files the change needs.
- Relative links between files; a test checks they resolve and that every
  file is reachable from its index.
- No planning references (feature, bug, release or step numbers, doc
  sections) in code, comments or tests: those belong in `docs/`.

## Decisions

- A decision is recorded in the design note of the Feature that needed
  it, under the ADR headings: **Context**, **Options** (a table: how, for,
  against), **Decision**, **Trade-offs**. No separate ADR folder.
- Decisions not yet made wait in the design's *Open decisions* section, or
  in *Requires Human Input* when the user must choose.

## UML

- **Mermaid only**, in the markdown, so it renders on GitHub and diffs as
  text. No PlantUML or ASCII art. `senior-architect`'s diagram generator
  may be a starting point with `--format mermaid`; trim what it draws to
  what matters.
- Use the diagram that answers the question: `flowchart` for deployment,
  packages and flows; `classDiagram` for structure; `sequenceDiagram` for
  interactions over time; `stateDiagram-v2` for lifecycles; `erDiagram`
  for data.
- Show the important 10–20 boxes, not every class. Name boxes as the code
  does.
- Change the diagram in the same change as the code.

## Data and databases

These replace `senior-architect`'s *Database Selection Workflow* (which
defaults to PostgreSQL for server applications).

- **OLTP** (many small writes, reads by key or recent time range: app
  state, a metrics recorder): SQLite (embedded, one file) or PostgreSQL
  (shared, many writers). Normalised tables, a primary key per table,
  indexes for the queries that run.
- **OLAP** (scans and aggregates over much history: reports, analysis):
  DuckDB or a columnar file; wide or star schemas; partition by time.
- **Files:** CSV for people and spreadsheets (always a header row, UTF-8,
  units in column names); JSON / JSON Lines for nested records and logs;
  Parquet for columnar analysis (typed, compressed); Avro for row-wise
  streams with an evolving schema.
- **Schemas:** a version in the store; migrations that only add (new
  tables, new nullable columns) where possible; refuse to write a newer
  schema than the code knows.
- **Retention:** say how long each level is kept and the size cap, and
  enforce both without needing a restart; summarise (minute, hour) as data
  ages.
- **Security and permissions:** user data private by default (files
  `0600`, folders `0700`); least privilege for anything shared (a group, a
  dedicated user); no secrets in the database or logs.
- **Storage:** follow the platform's places: on Linux,
  `$XDG_STATE_HOME` for history and logs, `$XDG_CONFIG_HOME` for config,
  `$XDG_CACHE_HOME` for what can be rebuilt, `/var/lib/<app>` for system
  services.

## Time and other data standards

- Store and send every timestamp in **UTC** (epoch milliseconds, or ISO
  8601 with `Z`). Convert to local time only to show it, using the
  system's time zone; never store local time.
- Durations and intervals use monotonic clocks, not wall-clock time.
- Store numbers with their unit (in the column name or a units table);
  fixed-point integers where exactness matters.
- Text is UTF-8.

## Logging

- One log per program, in its state folder, rotated or capped in size.
- Levels: `ERROR` (something failed for the user), `WARNING` (degraded,
  carrying on), `INFO` (lifecycle: start, stop, settings that matter),
  `DEBUG` (detail, off by default).
- Timestamps in UTC; name the component; one event per line.
- Never log secrets, passwords or other users' data.

## Cohesion and decoupling

Patterns and their trade-offs are in `senior-architect`. In addition:

- Inject dependencies through one composition root; reach the OS only
  through small seams that tests fake.
- Pure, display-free functions for decisions and arithmetic; widgets and
  handlers stay thin.

## Refactoring

- **Light** (every change, if useful and small): remove duplication you
  touch, extract a helper from a long function, rename for clarity, delete
  dead code and stale comments. Keeps the tests green; no interface changes
  across layers.
- **Heavy** (its own planned feature): when the same thing is built
  several ways (many graphs with no shared base or library), when a
  responsibility belongs in another process or layer (a background monitor
  split from the GUI), or when an interface across layers changes. Plan it
  with steps and tests; do it in steps that each keep the tests green.

## Tracking work: Features, Bugs and Releases

**What each is**

- **Feature**: something the software should do.
- **Bug**: something it does wrong.
- **Release**: a set of built Features and fixed Bugs with a version tag.
  Work done since the last tag collects in *Unreleased*.

**Where each is documented** (`NN` is the number, two digits; `<slug>`
a few words of the title):

| What | Plan side (steps, status) | Design side (how) |
|---|---|---|
| Feature | `docs/plan/features/feature-NN-<slug>.md` | `docs/design/features/feature-NN-<slug>.md` |
| Bug | `docs/plan/bugs/bug-NN-<slug>.md` | `docs/design/bugs/bug-NN-<slug>.md` |
| Release | `docs/plan/releases/vX.Y.Z.md` | — |
| Unreleased work | `docs/plan/releases/unreleased.md` | — |
| Older planning units (history) | `docs/plan/archive/<kind>/` | — |
| Every Feature and Bug's dates, complexity and cost | `docs/work-log.csv` (see *The work log*) | — |

The two sides link to each other on their first lines.

**What each file holds**

- Feature plan: the status line first; the goal; the decisions settled
  with the user; a `Step | Create / change | Test` table (this is the
  spec); *Found while doing it* notes; superseded steps marked
  *(Superseded by ...)*, never deleted.
- Feature design: the status; the design, its decisions under the ADR
  headings (see *Decisions*) and its Mermaid diagrams.
- Bug plan: the status; *Seen* (the user's words); the cause; the steps;
  the regression test.
- Bug design: the cause in the code, and the fix's design.
- Release: the status (*Not released yet* or *Released <date> as tag …*);
  a one-paragraph description in users' words; *Features* and *Bugs
  fixed* as links; links to any archived units it shipped.

**Statuses**, the first line of each file:

| Feature | Bug |
|---|---|
| `*Open.*` → `*🚧 In progress.*` → `*✅ Built; in Unreleased.*` → `*✅ Built; in vX.Y.Z.*` | `*Open.*` → `*Fixed; in Unreleased.*` → `*Fixed in vX.Y.Z.*` |

**How the indexes and the log change** (`docs/PLAN.md` and
`docs/DESIGN.md` hold one line per file and no detail; the numbers are in
the log):

| Event | `docs/PLAN.md` | `docs/DESIGN.md` | `docs/work-log.csv` | Release files |
|---|---|---|---|---|
| Asked for, needs the user's input | — | a bullet under *Features* (or *Bugs*) *that Require Human Input* | `work_log.py add --kind … --title … --status needs-input` | — |
| New feature (or a waiting one settled) | a line under *Features* | `- 💡 [Feature N: title](design/features/…)` under *Features' design notes*; the waiting bullet goes | `work_log.py add --kind feature --no N --title …` (the waiting row gets its number) | — |
| New bug | a line under *Open bugs* | `- 💡 [Bug N: title](design/bugs/…)` under *Bugs' design notes* | `work_log.py add --kind bug --no N --title …` | — |
| Work starts | — | the bullet's 💡 becomes 🚧 (if it takes more than one session) | `work_log.py set --kind … --no N --status in-progress` | — |
| Feature built / bug fixed | its line moves to the *Built* (or *Fixed*) line | the bullet's mark becomes ✅ | `work_log.py done --kind … --no N --since <start> --complexity …` | added to `unreleased.md` |
| Release cut | a line under *Releases* | — | `Release` of the rows done since the last tag: `Unreleased` → `vX.Y.Z` | `unreleased.md` becomes `vX.Y.Z.md`; statuses say *in vX.Y.Z* |

**`docs/DESIGN.md`'s feature and bug sections** are plain lists, one bullet
per design note: a mark (✅ built or fixed, 🚧 in progress, 💡 not yet), then
`[Feature N: title](link)`. Each section opens with a line linking the
log: `**Data:** [work-log.csv](work-log.csv) …`.

## The work log

`docs/work-log.csv` is the record of every Feature and Bug: committed,
public, and written only by
`.claude/skills/software-project/scripts/work_log.py` (so its order and
quoting stay stable; a test checks it). **Update it every time** work is
asked for (even before it has a number), starts, is finished, or ships.
It holds nothing private: no names, emails, prompts or paths outside the
repository.

| Column | Holds |
|---|---|
| Kind, No | `Feature` or `Bug`; the number (empty while it waits for input) |
| Title | as its design note says |
| Status | `needs-input`, `open`, `in-progress`, `done` |
| Logged (UTC), Completed (UTC) | `YYYY-MM-DDTHH:MM:SSZ` (older work: the day) |
| Release | `vX.Y.Z` or `Unreleased` |
| Complexity | the scale below, judged when it's done |
| Steps | rows in the plan's step table |
| Minutes, Model Calls, Output Tokens, New Input Tokens, Cached Input Tokens | from `usage.py`; stages add up |
| Cost (USD, API estimate) | the calls at the Claude API's list prices (a subscription isn't billed per token; this sizes the work in money) |
| Models | the model IDs that did it |
| Plan, Design | its two files, relative to `docs/` |
| Notes | how a value was found when it wasn't measured |

**Complexity:** Very Easy (a line or two; minutes) · Easy (one file and
its test) · Moderate (a few files across a layer; a design note) ·
Complex (several layers, new tests and docs; a decision recorded) · Very
Complex (a new component or a cross-layer change in several steps) ·
Astronomical (over several releases or sessions).

```sh
W=.claude/skills/software-project/scripts/work_log.py
python3 $W add  --kind feature --no 41 --title "A work log"     # or --status needs-input, no --no
python3 $W set  --kind feature --no 41 --status in-progress
python3 $W done --kind feature --no 41 --since 2026-11-28T18:49:49Z --complexity Moderate
python3 $W check
```

Numbers are never reused; the next one is one more than the highest of
its kind, open or done. Keep both *Requires Human Input* subsections in
`docs/DESIGN.md` even when empty. Archived units are history: new work is
always a Feature or a Bug.

Every link to a numbered file is relative; the file opens from its number
without the index (`docs/plan/features/feature-19-*.md`).

## Memory and CPU

- Measure before optimising; keep a script that measures the app's own
  CPU and memory.
- Do no work nobody sees: pause what's off screen, stop sending when
  nobody subscribes, read lazily.
- Bound every buffer and history; cap files on disk.
- Keep idle cost near zero; batch writes (one transaction per few
  seconds, not per reading).

## Time and tokens spent

For every feature or bug implemented, measure what it cost:

1. Before starting it, note the UTC time: `date -u +%Y-%m-%dT%H:%M:%SZ`.
2. When it's done (tests pass, docs written), run
   `python3 .claude/skills/software-project/scripts/usage.py --since <that time>`.
3. Put its line (minutes, model calls, output tokens, new and cached
   input tokens, the API-price estimate) in the response's summary and in
   the plan file as *Cost:*. Work done together is measured together, and
   said so.
4. Record it in the log: `work_log.py done --since <that time>
   --complexity …` (see *The work log*), and mark its `docs/DESIGN.md`
   bullet ✅.

Cached input is the conversation re-read on every call; it grows with a
session's length, which is why long sessions cost more per change.

## The end of every response

**Every** response ends with these three parts, whatever it was: a code
change, a docs-only change, an answer to a question, or a turn
interrupted by a new message. Use these headings (a Stop hook looks for
them):

```markdown
**1. Summary**
What changed or was fixed, or what was answered; the paths of the docs
written or updated (or "no docs changed"); and which standing design
sections (goals, technology, architecture, runtime, open decisions) were
updated, or "none needed".
**Time and tokens**, one line per feature or bug implemented: from the
script in `software-project` (*Time and tokens*). Also record the line in
the feature's or bug's plan file (*Cost:*) and in `docs/work-log.csv`
(`work_log.py done`).

**2. Test report**
The commands run and their results (ran, passed, failed, skipped); say
which suites weren't run and why. "No code changed; tests not run" is a
valid report.

**3. Next**
a. Fix a bug or build a feature? The open bugs, the bugs and features
   that need the user's input, and the open features, one line each,
   from `docs/PLAN.md` and `docs/DESIGN.md`.
b. Create or update any documentation or Claude skills? (no list)
Plus anything waiting on the user (installs, approvals, commits).
```

# Feature 70: Proccoli on the software-engineering 1.11.0 standards

Plan: [plan/features/feature-70-the-software-engineering-1-11-0-standards.md](../../plan/features/feature-70-the-software-engineering-1-11-0-standards.md)

*✅ Built; in Unreleased.*

### Context

Proccoli was set up under the `software-engineering` plugin 1.0.0, with
its own `proccoli-engineer` skill. 1.11.0 moved most standards into
scripts that read a project's `docs/project-engineer.yml` (the release,
README, privacy and forge checks), added fixed names for the standing
design sections and three overviews, a Claude statement checked word for
word, platforms, and a CI and repository-settings standard.

### Options

| Option | For | Against |
|---|---|---|
| **The settings file and the project skill side by side** (chosen) | 1.11.0's scripts and checks work as they do everywhere; the skill keeps what only Proccoli has (its seams, the screenshot rules) | Two places to keep in step: the skill points at the settings for everything they hold |
| The project skill only | One place | None of 1.11.0's checks can run |
| Replace the skill with `project-engineer` | Least to keep | Loses Proccoli's own rules the settings can't say |

### Decision

Both: the settings file is the source for what 1.11.0's scripts read;
the skill defers to it and keeps Proccoli's particular rules. The checks
run from Proccoli's tests by importing the plugin's scripts (found as
`tests/skill_scripts.py` finds the work log's), and skip with a reason
when the plugin isn't there (CI).

### Trade-offs

CI has no plugin, so the checks that come from it run on the
maintainer's machine only; Proccoli's own tests (versions, docs, links)
still run everywhere.

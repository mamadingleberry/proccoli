# Feature 55: Engineering skills in their own repository

Design note: [design/features/feature-55-engineering-skills-in-their-own-repository.md](../../design/features/feature-55-engineering-skills-in-their-own-repository.md)

*✅ Built; in v0.9.0.* The skills repository is committed locally;
it's on GitHub as `mamadingleberry/mamadingleberry-claude-skills`.

**Asked for (2026-11-29):** "Where's the how-to guide for using the
work-log GUI? Also, I want these skills, other than proccoli-engineer, to
live in a separate github repository at ../mamadingleberry-claude-skills/.
This must include a template skill named `project-engineer`." Then: "This
generic repo also needs the hooks/ if not already migrated".

**Settled with the user:**

1. *How projects load the skills?* A Claude Code plugin marketplace
   (`mamadingleberry-claude-skills`, plugin `software-engineering`),
   installed with `/plugin`, as `engineering-skills` is.
2. *On GitHub now?* At first local only, for the user to publish; it's
   now on GitHub (`mamadingleberry/mamadingleberry-claude-skills`, in step
   with the local checkout as of 2026-11-29).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F55.1 | `../mamadingleberry-claude-skills`: `.claude-plugin/marketplace.json`, `software-engineering/.claude-plugin/plugin.json`, `skills/` (software-project with its scripts, software-design, software-testing, application-design, software-prototype), `hooks/hooks.json` and `response_ending.py`, README, LICENSE, Makefile | `claude plugin validate` on the marketplace and the plugin; `make check` there (38 tests: the scripts, the report and its window, the hook) |
| F55.2 | The skills made generic: script paths relative to the `software-project` skill's folder, no Proccoli examples | `grep`: no project names in the plugin |
| F55.3 | `project-engineer`: `proccoli-engineer` as a template with `<<placeholders>>` | Read through; validated with the plugin |
| F55.4 | `scripts/WORK_LOG_REPORT.md`: how to use the work-log report's window and text report | Checked against the window's controls |
| F55.5 | Proccoli: the five skills, the hook and their tests removed; `.claude/settings.json` loses its Stop hook; `tests/skill_scripts.py` finds the plugin's scripts; `tests/test_work_log.py` keeps only this repository's log checks (skipped without the plugin); `make worklog` uses the finder; CLAUDE.md, `proccoli-engineer`, §4 and §13 updated | `make check` |

## Added after (2026-11-29)

- **Prototype mode:** asked "does the project-engineer skill have a setup
  step to ask the user whether to toggle prototype mode ... if not, let's
  add it". `project-engineer` now starts with a **Mode** line and a setup
  step that asks prototype or full first, records it in the skill and in
  `CLAUDE.md`, and says how to switch; `software-prototype` knows the
  repository is the prototype's place in prototype mode. Proccoli is
  **Mode: full** (`proccoli-engineer`, `CLAUDE.md`).
- **A dependency tree:** asked "The proccoli-engineer skill must reference
  and/or be dependent on the software-project skill. this needs to be a
  dependency tree if possible with skills". Claude Code has no dependency
  field for skills, only for plugins: `software-engineering` depends on
  `engineering-skills` (`plugin.json` `dependencies`, enforced), and each
  skill, `proccoli-engineer` included, starts with a **Depends on:** line;
  the skills repository's `tests/test_skills.py` checks the tree has no
  loops. Proccoli's `.claude/settings.json` names the plugin and its
  marketplace.

- **A settings file instead of a template:** asked "Instead of making the
  project-engineer a template, it should reference a local config file in
  docs/project-engineer.yml, that the user is prompted to fill out when
  first running the skill". `project-engineer` is now one skill for every
  project: it reads `docs/project-engineer.yml` (name, mode, commands,
  seams, layers, tests, docs, version files). Its `scripts/project_config.py`
  writes the file (`init`, never over one), says what's missing for the
  mode (`check`) and prints it (`show`). On first use the skill asks the
  mode first, proposes the rest from the repository, writes only what the
  user confirms, and adds its line to `CLAUDE.md`; switching modes edits
  the file. Proccoli keeps its own `proccoli-engineer` (which wins, as the
  skill says), so it has no settings file.

## Found while doing it

- The plugin's `hooks/hooks.json` is loaded from its default place;
  naming it in `plugin.json` too can load it twice, so it isn't named.
- Until the plugin is installed in Claude Code, Proccoli's sessions have
  no general skills and no Stop hook: install it before the next session.

**Cost:** 14.5 min; 48 model calls; 60,726 output tokens, 75,258 new input tokens, 17,588,598 cached input tokens re-read; ~$5.34 at API prices (all stages).

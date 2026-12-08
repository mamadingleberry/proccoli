# Proccoli

A GTK 4 / libadwaita system monitor for the Linux desktop, in Python
(PyGObject, system packages only, no build step).

@VOICE.md
@AUDIENCE.md

## Every response ends the same way: no exceptions

Code change, docs-only change, a question answered, or a turn cut short
by a new message: **every** response ends with the three parts in the
`software-design` skill's *The end of every response* (its template is
the only copy): **Summary**, **Test report**, **Next**, then a selection prompt
(AskUserQuestion) for any decision left to the user. A Stop hook
(the software-engineering plugin's `response_ending.py`) sends a response
back once when a part is missing.

- `README.md`: the short page for someone deciding to try Proccoli,
  also installed with the guide and shown offline by *Help*;
  `docs/USER-GUIDE.md`: the full user guide (both for users only, no
  design details).
- `docs/DESIGN.md`: how it's built: an index of `docs/design/` (one file
  per section; features' and bugs' design notes in `features/` and
  `bugs/`), starting with `design/DESIGN_UML.md` and `design/DESIGN_DB.md`.
- `docs/PLAN.md`: the plan: current state, open bugs, features and the
  releases, an index of `docs/plan/` (one file per feature, bug and
  release; the old milestones in `plan/archive/`).

## Every change

**Mode: full.** Before any change, load the `proccoli-engineer` skill.
Proccoli's settings for the plugin (commands, platforms, git, forge,
version files, the AI statement) are in `docs/project-engineer.yml`.

**Before making any change, load the `proccoli-engineer` skill**
(`.claude/skills/proccoli-engineer/SKILL.md`), which loads
`software-project` and through it `software-design`, `software-testing`
and the kind skills for a desktop app and a service (`kind-desktop-app`,
`kind-service`: `project_config.py skills` lists them). Follow them.

**The `software-engineering` plugin is required** (marketplace
`mamadingleberry-claude-skills`, checked out at
`../mamadingleberry-claude-skills`): it holds those four skills,
`software-prototype`, the work-log scripts (`work_log.py`,
`project_overview_report.py`, `usage.py`: in its `software-project` skill's
`scripts/` folder; `tests/skill_scripts.py` finds them) and the Stop hook.
It's named in `.claude/settings.json`
(`enabledPlugins`, `extraKnownMarketplaces`: the GitHub repository), and
it depends on `engineering-skills`, which installing it enables. If it
isn't installed, ask the user to run
`/plugin marketplace add mamadingleberry/mamadingleberry-claude-skills`
(on GitHub; or `../mamadingleberry-claude-skills`, the local checkout) and
`/plugin install software-engineering@mamadingleberry-claude-skills`.
The skills form a tree: `proccoli-engineer` → `software-project` →
`software-design`, `software-testing`, `kind-desktop-app`, `kind-service` →
`engineering-skills`.

**The `engineering-skills` plugin is required** (alirezarezvani/claude-skills,
marketplace `claude-code-skills`): it supplies the generic engineering
standards. Use its `engineering-skills` router and the one skill a task
needs (`senior-architect`, `tdd-guide`, `red-green-proof`,
`code-reviewer`, `senior-security`...). Our skills replace only what it
doesn't cover, and win where they differ. If it isn't installed, ask the
user to run `/plugin marketplace add alirezarezvani/claude-skills` and
`/plugin install engineering-skills@claude-code-skills`.

In short, with each change:

1. **Design for testing:** dependency injection through
   `context.build_context()`; OS access only through `SysRoot` and
   `System`; logic in display-free modules.
2. **Add tests:** unit tests without a display, smoke tests for UI;
   `make test` and `make ui-test` must pass.
3. **Update `docs/PLAN.md`, `docs/DESIGN.md`, `docs/USER-GUIDE.md` and `README.md`** as needed,
   with `DESIGN_UML.md` and `DESIGN_DB.md` and other Mermaid diagrams.
   **With every request, check the standing design sections** (goals and
   non-goals, technology decisions, architecture, runtime flow, open
   decisions) against what the request changes, and say in the summary
   which were updated (`software-design`, *Documentation layout*).
4. **Do light refactoring** where the change touches code that needs it.
5. **End each response** as the section above says.
6. **No planning references in code:** never put feature, bug, release,
   milestone or step numbers, `DESIGN.md` / `PLAN.md` section references,
   or other planning metadata in code, comments, docstrings, tests,
   scripts or data files ("(M72)", "Feature 19", "Bug 8",
   "DESIGN.md §9.2"). Say what the code does and why in plain words; the
   history belongs in `docs/`. `tests/test_static.py` checks it.
7. **Read and write the docs as indexes:** read `docs/PLAN.md` and
   `docs/DESIGN.md` (both short), then open only the files the change
   needs; never read the whole `docs/` tree. Features, bugs and releases
   are documented and indexed as `software-design`'s *Tracking work*
   section says, and nowhere else. `tests/test_docs.py` checks that links
   resolve, every file is reachable from its index, and each index stays
   under 32 KB.
8. **Releases** (only when asked): as `software-project` says; publish on
   GitHub only when the user says so.

## Commands

```sh
make run        # from the checkout (PYTHONPATH=src python3 -m proccoli)
make demo       # a made-up computer: every page, nothing real
make test       # tests that need no display; quiet: one line, or the failures
make ui-test    # all tests on a private headless Broadway display; quiet
make check      # everything, quietly: run before saying a change is done
make test-verbose / make ui-test-verbose   # every test by name (people, not the agent)
make screenshots  # the UI scenes into tests/ui/out (visual changes, releases)
make man         # data/man/*.1 from the programs' options (after changing one)
make worklog     # the work-log report: the plugin's project_overview_report.py (make worklog-text)
```

Run tests quietly (`make test`, `make check`) and read their output as
it is; never run the `-verbose` targets or pipe through `grep`/`tail`
just to shorten them: a full run's output is ~36 000 tokens.

## Platform floor

x86_64; Ubuntu 24.04 (tested) / Debian 13 / any recent Linux: Python 3.10+, GTK 4.10+, libadwaita 1.5+ (Ubuntu
24.04 ships GTK 4.14, libadwaita 1.5, GLib 2.80, PyGObject 3.48). Any newer
GTK, libadwaita or GLib API must be feature-checked with a fallback.


**At the start of a session** without the plugin check in its context, run `python3 .claude/hooks/software-engineering-check.py < /dev/null` and answer what it says (`project-engineer`, *When the plugin isn't enabled*).
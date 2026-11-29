# Feature 55: Engineering skills in their own repository

Plan: [plan/features/feature-55-engineering-skills-in-their-own-repository.md](../../plan/features/feature-55-engineering-skills-in-their-own-repository.md)

*Built.* The general skills, the work-log scripts and the Stop hook live
in `../mamadingleberry-claude-skills`, a plugin marketplace with one
plugin, `software-engineering`. Proccoli keeps only its own skill,
`proccoli-engineer`.

```mermaid
flowchart LR
    subgraph skills["mamadingleberry-claude-skills"]
      M[".claude-plugin/marketplace.json"] --> P["software-engineering plugin"]
      P --> S["skills: software-project (scripts), software-design,<br/>software-testing, application-design, software-prototype,<br/>project-engineer (template)"]
      P --> H["hooks: Stop → response_ending.py"]
    end
    subgraph proccoli["proccoli"]
      E[".claude/skills/proccoli-engineer"] -->|loads| S
      F["tests/skill_scripts.py"] -->|finds| SC["work_log.py, work_log_report.py"]
      T["tests/test_work_log.py"] --> F
      MK["make worklog"] --> F
    end
    P -. "/plugin install" .-> proccoli
```

## Decision: a plugin marketplace

**Status:** accepted (2026-11-29), the user's choice.

**Context:** the skills are generic and should serve other projects;
Proccoli already loads `engineering-skills` as a plugin.

**Decision:** a marketplace repository with one plugin; a project
installs it once with `/plugin`. Scripts are found from the skill's own
folder, so nothing depends on where the plugin is installed.

| Option | For | Against |
|---|---|---|
| **Plugin marketplace** | Works for any clone on any machine; versioned; hooks ship with the skills | Proccoli's tests can't import the scripts from a fixed path (a finder, and skips without the plugin) |
| Git submodule and symlinks | Paths stay as they were | Every clone needs the submodule; symlinks break on some systems |
| Symlinks to the sibling folder | Simplest | Only works where both folders sit side by side |

**Consequences:** the scripts' own tests run in the skills repository.
Proccoli checks only its own `docs/work-log.csv`, with the plugin's
`work_log.py` found by `tests/skill_scripts.py` (`$SKILLS_DIR`, the
sibling checkout, or Claude Code's installed copy).

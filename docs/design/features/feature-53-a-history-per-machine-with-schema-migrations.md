# Feature 53: A history per machine, with schema migrations

Plan: [plan/features/feature-53-a-history-per-machine-with-schema-migrations.md](../../plan/features/feature-53-a-history-per-machine-with-schema-migrations.md)

*Open: a proposed refactor, not built.*

A history file doesn't say which machine wrote it, and the schema has only ever gained tables, with no way to migrate. This records the machine in each history and adds numbered, tested migrations.

```mermaid
flowchart LR
    O[("history v2")] --> M1["migrate_to_3: machine in meta"]
    M1 --> M2["migrate_to_4: stable IDs (Feature 49)"]
    M2 --> N[("history v4")]
    N --> R["readers check machine_id"]
```

## Decision: numbered migrations and the machine in every history

**Status:** proposed (2026-11-29).

**Context:** Histories from several machines (Features 17, 25) and table renames (Feature 49) are planned.

**Decision:** Add a migration list and record the machine's identity in `meta`.

| Option | For | Against |
|---|---|---|
| **Numbered migrations, machine in meta** | Every upgrade tested from a fixture; histories say whose they are | Fixtures to keep per version |
| Add tables only, as so far | Simple | No renames or rewrites ever; histories of several machines can't be told apart |
| One file per machine, named by host | No schema change | A renamed host loses its history; copied files are ambiguous |

**Consequences:** Each schema change becomes a migration with a test. `DESIGN_DB.md` lists the versions and what each changed.

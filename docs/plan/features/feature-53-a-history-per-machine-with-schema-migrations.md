# Feature 53: A history per machine, with schema migrations

Design note: [design/features/feature-53-a-history-per-machine-with-schema-migrations.md](../../design/features/feature-53-a-history-per-machine-with-schema-migrations.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium. **Depends on:** nothing. **Helps:** Features 17 (several machines' histories), 25 (the machine history beside a person's own), 49 (renaming tables).

**Why (what the survey found):**

- A history file doesn't say which machine it's from: `meta` holds only `schema` and `writer` (`core/history_db.py`). Feature 17's hub reads several machines' histories, and Feature 25 shows a machine history beside a person's own; both need to know whose data they hold (machine ID, host name, architecture).
- Schema changes so far only added tables (`SCHEMA_VERSION = "2"`, "An older database gains the new tables above; nothing to migrate"). Feature 49 needs to rename device tables, and other changes will follow; there's no place for ordered, tested migration steps, and an older Proccoli refuses a newer file (`NewerSchema`) with no way back.

**Goal:** Each history records its machine (`/etc/machine-id`, host name, architecture, Proccoli version) in `meta`; `HistoryDb` runs numbered migrations in order, each in a transaction with a test from a fixture database of the version before; a backup is kept before a migration that rewrites data.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F53.1 | `core/history_migrations.py`: `MIGRATIONS = [(3, migrate_to_3), ...]`, run in order inside a transaction | A fixture database of each old version upgrades to the newest |
| F53.2 | `meta`: `machine_id`, `hostname`, `arch`, written on open by the writer | Unit: a new history records them; an old one gains them |
| F53.3 | Readers check the machine: a history from another machine (a copied file) is shown as that machine's | Unit with a fixture from another machine ID |
| F53.4 | A backup (`history.sqlite3.bak-v2`) before a migration that rewrites tables | The backup exists and opens |

**Risks and open points:**

- `/etc/machine-id` is the same on cloned images; the host name and the first boot time help tell them apart.

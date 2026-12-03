# Feature 88: Parts and roles in the history

Design note: [design/features/feature-88-parts-and-roles-in-the-history.md](../../design/features/feature-88-parts-and-roles-in-the-history.md)

*Not started.*

**Asked for (2026-12-03):** from [Spike 25](../../plan/spikes/spike-25-every-component-can-be-swapped-over-time.md), whose recommendations the user accepted.

**Goal:** the history keeps each part with its own readings, and which part filled each place (role) and when; schema 3, in the library's history database.

**Decided:**
- 2026-12-03: Spike 25's recommendations; part identity, roles and swaps, the made-up computer's counts and swaps, and the demo's switch go in `mamadingleberry-app` first (the user).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F88.1 | In the library's `core.history_db`: the `part`, `role` and `fitting` tables, schema 3 and its migration | the library's tests: a swap closes one fitting and opens another; a role's readings joined across a swap |
| F88.2 | The recorder writes parts and fittings; today's `d_<id>` tables become the parts fitted now | `test_history_store.py`: the migration from a version 2 file; a swap of each kind |
| F88.3 | Housekeeping drops a part with no readings left; *Forget* through the recorder | a forgotten part's rows and tables go; 50 parts stay quick |
| F88.4 | Exports name the part's model and label; `DESIGN_DB.md` | `test_export.py` |

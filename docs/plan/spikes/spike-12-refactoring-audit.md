# Spike 12: Refactoring audit

Design note: [design/spikes/spike-12-refactoring-audit.md](../../design/spikes/spike-12-refactoring-audit.md)

*✅ Answered: light refactoring done; Features 78 and 79 logged, and the GPU clones added to Feature 46.* See *Answer* in the design note.

**Question (2026-12-02):** the ending offered a refactoring audit (115
items finished and none done yet), and the user chose *Refactoring audit*.

**Unblocks:** which heavy refactorings become Features.

## Steps

| Step | Look at | How |
|---|---|---|
| I12.1 | Every tracked source file (the first audit) | `refactor_check.py --audit` (the plugin's 1.31.0 script: 1.20.1-dev has no `--audit`) |
| I12.2 | Each finding | Light refactoring now, with the tests green; heavy ones proposed as Features |
| I12.3 | The results | The design note's table; the user picks the Features |

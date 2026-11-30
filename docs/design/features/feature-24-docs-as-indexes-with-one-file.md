# Feature 24: The docs as short indexes, with one file per topic

Plan: [plan/features/feature-24-docs-as-indexes-with-one-file.md](../../plan/features/feature-24-docs-as-indexes-with-one-file.md)

*✅ Built in v0.6.0. Written after the fact (the standards audit, [Spike 5](../spikes/spike-05-standards-audit.md)): Feature 24 came before design notes; this says how it works now.*

### How it works

- **`docs/PLAN.md` and `docs/DESIGN.md` are indexes:** each keeps the working rules or the design's purpose, the current state and one linked line per item. Everything else is a file of its own, so a change opens only what it needs instead of reading hundreds of kilobytes.
- **One file per topic,** named so it can be found without the index: `plan/features/feature-NN-<slug>.md` with its design note in `design/features/`, the same for `bugs/` and `spikes/`, `plan/releases/` for releases, `plan/archive/milestones/` for the old milestones, and `design/NN-<slug>.md` for each design section. Each plan file links its design note, and back.
- **The plugin's `software-design` skill** now owns the layout (*Tracking work*, `skeleton.py`), and `work_log.py` with the cross-check keeps the index lines, marks and runs in step with `docs/work-log.csv`.
- **`tests/test_docs.py` keeps it so:** every relative link resolves, every file in `docs/` is reachable from its index, and each index stays under 32 KB.

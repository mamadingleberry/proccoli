# Feature 45: A package per program

Design note: [design/features/feature-45-a-package-per-program.md](../../design/features/feature-45-a-package-per-program.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium. **Depends on:** nothing (easier after Feature 44). **Helps:** Features 16, 17, 25; packaging (`packaging/split.py`).

**Why (what the survey found):**

- The recorder (`proccoli`) is spread over top-level modules named after its old name: `metrics.py` (its `main`, the `--once`, `--status`, `--watch` and boot options), `metrics_service.py` and `metrics_bus.py`. `--watch` has its own package (`watch/`), and the Web GUI and the machine recorder (`--web`, `--system`, `--url`) would add more options to `metrics.py`'s one `main`.
- `metrics.py`'s `main` is a chain of `if args.watch`, `if args.status`, `if args.start_at_boot`, `if args.once`; each new mode adds a branch and its imports.
- `packaging/split.py` decides which install a file goes in by lists of directories and files (`GUI_DIRS`, `GUI_FILES`, `GUI_IN_DOMAIN`), which grow as programs are added.

**Goal:** One package per program, each with its own `main`: `recorder/` (the service, its bus names, recording), `watch/`, `web/` (Feature 16), and the window's `ui/`; a small `cli.py` that maps `proccoli`'s options to them. The install split follows the packages.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F45.1 | `recorder/`: `metrics.py`, `metrics_service.py`, `metrics_bus.py` moved in as `main.py`, `service.py`, `bus.py`; no behaviour change | The whole suite; `tests/test_static.py`'s import rules updated |
| F45.2 | `cli.py`: `proccoli` and its options dispatch to each program's `main` (one import per mode, made only when chosen) | Each option's command line reaches the right `main`; `--help` lists them |
| F45.3 | `packaging/split.py` by package: `ui/`, `helper/` and the GPU views for `proccoli-gui`, the rest for `proccoli` | The packaging tests: same files in each `.deb` as before the move |
| F45.4 | Docs: §4.1's package layout, `DESIGN_UML.md` | `tests/test_docs.py` |

**Risks and open points:**

- A pure move touches most imports; best done when no other feature is half-built.
- systemd units and `install.sh` name `proccoli`'s entry point; they keep the same command.

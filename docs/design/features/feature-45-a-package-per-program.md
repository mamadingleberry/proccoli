# Feature 45: A package per program

Plan: [plan/features/feature-45-a-package-per-program.md](../../plan/features/feature-45-a-package-per-program.md)

*Open: a proposed refactor, not built.*

The recorder lives in top-level modules still named after its old name (`metrics*.py`), and its one `main` grows a branch per mode. This gives each program its own package and `main`, with one small dispatcher.

```mermaid
flowchart TB
    CLI["proccoli (cli.py)"] --> REC["recorder/: main, service, bus"]
    CLI --> WAT["watch/"]
    CLI --> WEB["web/ (Feature 16)"]
    GUI["proccoli-gui"] --> UI["ui/"]
    REC & WAT & WEB & UI --> LIB["core/, devices/, gpu/, processes/, protocol/, client/"]
```

## Decision: a package per program, the library shared

**Status:** proposed (2026-11-29).

**Context:** Two programs exist (the recorder with `--watch`, the window); the Web GUI and the machine recorder are planned.

**Decision:** Move the recorder into `recorder/`, add `cli.py`, and make the install split follow packages.

| Option | For | Against |
|---|---|---|
| **A package per program** | Each program's code in one place; the split follows directories | A large move of files |
| Keep adding options to `metrics.py` | No move | One `main` growing a branch per mode; the old name stays |

**Consequences:** Import paths change once. New programs (`web/`) start as a package with their own `main` and tests.

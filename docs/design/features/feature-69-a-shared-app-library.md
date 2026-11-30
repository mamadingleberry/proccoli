# Feature 69: A shared app library: mamadingleberry-app

Plan: [plan/features/feature-69-a-shared-app-library.md](../../plan/features/feature-69-a-shared-app-library.md)

*Cancelled (2026-11-30): moved to the library itself, `mamadingleberry-app` (its Feature 1), at the user's request; kept here as history. Proccoli's side (the synced copy at `src/mamadingleberry_app/`) comes with that work.*

### Context

Proccoli grew pieces that aren't about monitoring a computer: a theme
with color-blind palettes and contrast checks, charts with No Data
marks and hover boxes, titled sections, an About builder, UTC logging
with caps, settings with pinned profiles, a quiet test runner, a
headless screenshot harness that shoots light and dark pairs, static
checks for the maintainer's rules, and man pages from argparse. Another
app would copy them.

### Shape

```mermaid
flowchart TB
    subgraph lib["mamadingleberry-app"]
        CORE["core: units, textsafe, logging, settings,<br/>ticker, palettes and styles (no display)"]
        UI["ui: theme, charts, sections, dialogs,<br/>cursor, markup (GTK 4 / libadwaita)"]
        TEST["testing: quiet runner, headless display,<br/>screenshots, static checks"]
        PKG["packaging: .deb, checksums, man pages"]
        UI --> CORE
    end
    subgraph p["Proccoli"]
        REC["proccoli (recorder)"]
        WIN["proccoli-gui (window)"]
    end
    REC --> CORE
    WIN --> UI
    WIN --> CORE
```

The display-free half must stay importable without GTK, as Proccoli's
recorder (`packaging/split.py`) never imports it.

### Options (how Proccoli gets it)

| Option | For | Against |
|---|---|---|
| Its own `.deb` | One copy on a system; other apps share it | A third package to build, version and install in step |
| A copy in Proccoli's tree (subtree or synced folder) | Proccoli still installs from one checkout; no new package | Two copies to keep in step |
| A git submodule | Exact version pinned | Extra steps to clone; the `.deb` build must include it |

### Decision

A synced copy (`src/mamadingleberry_app/`), import name
`mamadingleberry_app` with `core` and `ui` halves, 0BSD, the standards'
rules in the skills repository and their code here. A copy rather than a
`git subtree` of the whole repository: a subtree would bring the
library's tests and docs into Proccoli's tree too.

### Trade-offs

Two copies to keep in step: the sync script records the library's
version, and a test fails if Proccoli's copy was edited by hand instead
of in the library.

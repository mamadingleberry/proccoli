# Feature 51: Layered settings for every program

Plan: [plan/features/feature-51-layered-settings-for-every-program.md](../../plan/features/feature-51-layered-settings-for-every-program.md)

*Open: a proposed refactor, not built.*

Settings come from GSettings only, which a headless machine may not have, and the machine recorder adds a second source. This puts the machine file, the person's settings and the defaults in layers behind one `Settings`.

```mermaid
flowchart LR
    M["/etc/proccoli/recorder.conf<br/>(read-only)"] --> L["LayeredStore"]
    U["dconf, or a key file without dconf"] --> L
    D["schema defaults"] --> L
    L --> S["Settings: get, is_fixed"]
    S --> R["recorder"] & W["window"] & T["--watch"] & B["--web"]
```

## Decision: layered stores behind one Settings

**Status:** proposed (2026-11-29).

**Context:** A second settings source (the machine file) is being added, and headless machines may have no dconf.

**Decision:** Layer the stores and mark keys the machine sets as fixed.

| Option | For | Against |
|---|---|---|
| **Layered stores** | One API; machine values shown as fixed; works without dconf | Change notifications through layers |
| Machine file read separately | Simple now | Two ways of reading settings; Preferences has to know both |

**Consequences:** `machine_config.py` becomes one store among others. Preferences' padlock covers machine-set keys as well as Lightweight Mode's.

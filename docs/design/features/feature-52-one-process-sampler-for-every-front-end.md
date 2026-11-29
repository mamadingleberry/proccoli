# Feature 52: One process sampler for every front end

Plan: [plan/features/feature-52-one-process-sampler-for-every-front-end.md](../../plan/features/feature-52-one-process-sampler-for-every-front-end.md)

*Open: a proposed refactor, not built.*

The window and `--watch` each scan `/proc` with their own monitor, and the Web GUI would add a third. This makes one display-free sampler they all wrap.

```mermaid
flowchart LR
    P["/proc via SysRoot"] --> S["ProcessSampler (no GObject)"]
    R["protocol readings: GPU use per process"] --> S
    S --> W["window tables"] & T["--watch Processes"] & B["Web GUI busiest processes"]
```

## Decision: one sampler, wrapped by each front end

**Status:** proposed (2026-11-29).

**Context:** Three front ends need the process table; each would scan `/proc`.

**Decision:** Extract a GObject-free `ProcessSampler`; decide on serving it from the recorder only after measuring.

| Option | For | Against |
|---|---|---|
| **A shared sampler, each front end scans** | One code path; each shows what its user may see | Several scans when several front ends are open |
| The recorder serves processes | One scan | The recorder grows; per-user views get harder |

**Consequences:** `ProcessMonitor` becomes a thin GObject wrapper for the window. The web server uses the sampler directly.

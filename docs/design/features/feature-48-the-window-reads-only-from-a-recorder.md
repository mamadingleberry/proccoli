# Feature 48: The window reads only from a recorder

Plan: [plan/features/feature-48-the-window-reads-only-from-a-recorder.md](../../plan/features/feature-48-the-window-reads-only-from-a-recorder.md)

*Open: a proposed refactor, not built.*

The window can still read devices itself, for `--demo` and tests, beside its real path through the recorder. This makes the recorder its only source, with a demo recorder and a test recorder.

```mermaid
flowchart LR
    D["demo devices"] --> DR["proccoli --demo<br/>(private bus name)"]
    F["fixture devices"] --> TR["in-process recorder<br/>(test bus)"]
    R["real devices"] --> RR["proccoli"]
    DR & TR & RR --> C["RecorderClient"] --> W["window"]
```

## Decision: one path for the window's readings

**Status:** proposed (2026-11-29).

**Context:** Real use goes through the recorder; demo and tests take a second path that real use never does.

**Decision:** Run the demo and the tests through a recorder too, and remove the window's local path.

| Option | For | Against |
|---|---|---|
| **Always through a recorder** | One path, tested by every test; the demo works in `--watch` and the Web GUI | Slower tests; a large change |
| Keep both paths | Fast tests | Two code paths; the real one less tested |

**Consequences:** `build_context()` loses its local-device branch for the window. The demo becomes a recorder mode, useful for screenshots of `--watch` and the Web GUI too.

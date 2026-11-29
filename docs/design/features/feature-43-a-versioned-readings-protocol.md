# Feature 43: A versioned readings protocol

Plan: [plan/features/feature-43-a-versioned-readings-protocol.md](../../plan/features/feature-43-a-versioned-readings-protocol.md)

*Open: a proposed refactor, not built.*

Today the recorder's readings on the wire are its Python classes turned into JSON. This makes the format a documented contract with a version, so the window, `--watch`, the Web GUI and other machines can read it without Proccoli's classes.

```mermaid
flowchart LR
    subgraph Today
      S1["Snapshot classes"] -->|"__type__ JSON"| W1["window: decode to classes"]
      S1 -->|"__type__ JSON"| T1["--watch: picks fields by hand"]
    end
    subgraph Proposed
      S2["Snapshot classes<br/>(recorder only)"] --> P["protocol/: documented messages, v1"]
      P -->|D-Bus| W2["window"]
      P -->|D-Bus| T2["--watch"]
      P -->|SSE| B["Web GUI"]
      P -->|"SSH, JSON lines"| H["Feature 17 hub"]
    end
```

## Decision: a documented message format, separate from the classes

**Status:** proposed (2026-11-29).

**Context:** Three new readers are planned (the Web GUI, the hub over SSH, a machine recorder on the system bus), one of them in another language and one on another machine.

**Decision:** Write the format down (`PROTOCOL.md` and JSON Schemas), give it a version, and keep the snapshot classes inside the recorder.

| Option | For | Against |
|---|---|---|
| **A documented JSON format with a version** | Any language reads it; versions can differ between machines; testable against a schema | One mapping from each snapshot class to write and keep up |
| Keep the class-tagged JSON | No work | Every reader depends on Python class names; breaks across versions without warning |
| A binary format (protobuf, CBOR) | Smaller messages | A new dependency; JSON already fits D-Bus strings, SSE and SSH lines |

**Consequences:** Each snapshot class gets an `encode` to the documented form. Changing a field becomes a protocol change, with its version and a note in `PROTOCOL.md`.

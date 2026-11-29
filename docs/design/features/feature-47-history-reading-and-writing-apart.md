# Feature 47: History reading and writing apart

Plan: [plan/features/feature-47-history-reading-and-writing-apart.md](../../plan/features/feature-47-history-reading-and-writing-apart.md)

*Open: a proposed refactor, not built.*

One class both writes the history (the recorder) and reads it (the window), switched by flags, and the window still carries a writer mode for tests. This splits a writer for the recorder from a reader for everyone else.

```mermaid
flowchart LR
    REC["recorder"] --> HW["HistoryWriter<br/>(lock, commits, roll-ups, import)"]
    HW --> DB[("history.sqlite3")]
    DB --> HR["HistoryReader<br/>(ranges, spans, info; reopens a snapshot)"]
    HR --> WIN["window graphs, exports"]
    HR --> WEB["Web GUI /api/history"]
    HR --> HUB["--history --json (Feature 17)"]
```

## Decision: separate writer and reader classes

**Status:** proposed (2026-11-29).

**Context:** One writer exists in practice (the recorder); readers are multiplying and some can't write.

**Decision:** Split `HistoryStore` into `HistoryWriter` and `HistoryReader`; the window keeps only the reader.

| Option | For | Against |
|---|---|---|
| **Writer and reader apart** | Each class does one job; readers need no GObject or lock | Tests that wrote history through the window need another way |
| Keep one class with flags | No change | Every reader carries writer code; the take-over path stays without real use |

**Consequences:** The window can't write history even by mistake. A reader is cheap enough for the web server and the SSH history command.

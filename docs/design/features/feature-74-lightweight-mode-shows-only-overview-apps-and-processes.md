# Feature 74: Lightweight Mode shows only Overview, Apps and Processes

Plan: [plan/features/feature-74-lightweight-mode-shows-only-overview-apps-and-processes.md](../../plan/features/feature-74-lightweight-mode-shows-only-overview-apps-and-processes.md)

*✅ Built; in Unreleased.*

### Context

Lightweight Mode ([Feature 1](feature-01-lightweight-mode.md), [Feature 8](feature-08-lightweight-mode-small-charts-on-the.md)) keeps every page. It builds device pages only when they're opened and lets them go a minute after you leave. Each device page still shows its main chart, and the sidebar offers *Icons Only* or *Hidden*. The Overview already shows every device's readings with a small chart, so in this mode the device pages mostly repeat it. Dropping them leaves three pages, *Overview*, *Apps* and *Processes*: less memory, less code running, and a simpler window.

### Options

Questions to settle before the work starts:

| Question | Options | Recommended |
|---|---|---|
| Clicking a device on the Overview | nothing; or show a hint to turn Lightweight Mode off for the device's page | nothing, with no hand cursor on the device |
| The sidebar's styles | keep *Icons Only* and *Hidden*; or also allow *Full* now that there are three entries | allow *Full*: three entries fit, and their names help |
| GPU details | as now (not started) | as now |
| `proccoli-gui --page <device>` in Lightweight Mode | open the Overview; or refuse with a message | open the Overview, and log why |

### Decision

Settled with the user on 2026-11-30:

- **Overview clicks:** nothing, and no hand cursor on a device.
- **Sidebar:** *Full* allowed again, but every entry's graph is a progress bar in Lightweight Mode; each entry's own graph type is kept for the full window.
- **GPU details** and **a device page asked for** (`--page`, the remembered last page): the recommended options above.

### Design

```mermaid
flowchart LR
    P["Profile.pages<br/>(Lightweight: overview, apps, processes)"] --> O["Profile.opens(kind)"]
    O --> S["StackSidebar: rows of other kinds hidden<br/>(entries kept: colors, Overview cards)"]
    O --> W["MainWindow.select_page: False for other kinds<br/>(sidebar, Go To, back, cards)"]
    O --> G["Go To: other kinds left out"]
    O --> C["OverviewCard.opens: no hand cursor, no navigation"]
    Pins["LIGHTWEIGHT_PINS: sidebar-meter-type = progress-bar,<br/>sidebar-graph-types = {}; sidebar-style no longer pinned"] --> S
```

- **`Profile.pages`** (`core/profile.py`): the `PageKind` values a profile can open, `None` for every kind; `Profile.opens(kind)` answers. Lightweight Mode's is `LIGHTWEIGHT_PAGES`.
- **The device pages stay registered** as lazy stubs (`StubPage`): the sidebar's entries are what the Overview's cards, colors and group bars come from, so removing them would empty the Overview. Their rows are hidden (`SidebarArrangement._apply_groups`), and since nobody can open them they're never built.
- **Every way to a page goes through `MainWindow.select_page`**, which refuses the kinds the profile can't open: a sidebar row (hidden anyway), *Go To* (left out), back and forward, a card and the busiest tables (Apps and Processes only).
- **The sidebar:** `sidebar-style` is no longer pinned, so *Full* is back in the main menu and Preferences; `sidebar-meter-type` and `sidebar-graph-types` are pinned so each entry's meter is a progress bar. Preferences shows the *Graph Type* row with its padlock.

### Trade-offs

Someone in Lightweight Mode loses the per-device detail (the Processor's per-core lines, a drive's other charts) until they turn the mode off. That's the point of the mode, and the Overview keeps every reading. The full window doesn't change.

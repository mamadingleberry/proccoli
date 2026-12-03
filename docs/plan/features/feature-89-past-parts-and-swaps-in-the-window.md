# Feature 89: Past parts and swaps in the window

Design note: [design/features/feature-89-past-parts-and-swaps-in-the-window.md](../../design/features/feature-89-past-parts-and-swaps-in-the-window.md)

*Not started.*

**Asked for (2026-12-03):** from [Spike 25](../../plan/spikes/spike-25-every-component-can-be-swapped-over-time.md), whose recommendations the user accepted.

**Goal:** *Previously Installed* lists on each page, a swap marker on a role's graph, a removed part's page, *Forget…*, *Rename…* and a notice for a new part.

**Decided:**
- 2026-12-03: Spike 25's recommendations; part identity, roles and swaps, the made-up computer's counts and swaps, and the demo's switch go in `mamadingleberry-app` first (the user).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F89.1 | In the library: the swap marker on its graph (hover: "Replaced: old → new") | the library's graph tests |
| F89.2 | Each page's *Previously Installed* list (model, label, *Installed*, *Removed*), opening the part's page | UI smoke tests with several past parts |
| F89.3 | A removed part's page: graphs to *Last Seen*, a banner, *Forget…* and *Rename…* | UI smoke tests |
| F89.4 | A dismissible banner the first time a new part is seen | UI smoke tests |
| F89.5 | Lightweight Mode's list; the user guide; the screenshots | `make check`, screenshots |

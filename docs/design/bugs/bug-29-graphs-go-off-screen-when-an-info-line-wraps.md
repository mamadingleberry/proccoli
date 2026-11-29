# Bug 29: Graphs go off screen when an info line wraps

Plan: [plan/bugs/bug-29-graphs-go-off-screen-when-an-info-line-wraps.md](../../plan/bugs/bug-29-graphs-go-off-screen-when-an-info-line-wraps.md)

*Fixed.* `FittingPage` fits a page again only when `fit_key()` changes
([§9.1](../09.1-widgets.md)). `group_height` measures the space taken
by titles and info lines on every fit, but the key itself held only the
viewport's size and the legends' heights. So when an info line wrapped
as its text changed, nothing triggered a new fit.

**Fix:** `DevicePage.fit_key` adds, for each fitting graph, its
`Adw.PreferencesRow`'s height minus the graph's own height: the title
and info line around it. Any wrap changes the key at the next allocation,
and the page fits again on idle. Graphs changing their own height don't
change this value, so a fit can't trigger itself.

```mermaid
flowchart LR
    T["set_info: text wraps"] --> A["size_allocate"]
    A --> K{"fit_key: row height − graph height changed?"}
    K -->|yes| F["fit on idle: group_height"]
    K -->|no| N["nothing"]
```

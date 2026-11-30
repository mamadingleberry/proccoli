# Feature 62: A hand cursor on everything clickable

Plan: [plan/features/feature-62-a-hand-cursor-on-everything-clickable.md](../../plan/features/feature-62-a-hand-cursor-on-everything-clickable.md)

*✅ Built; in v1.0.0.*

`ui/cursor.py`'s `clickable()` sets the `pointer` cursor (a hand) on
widgets that open something when clicked but don't look like buttons:
`OverviewCard` (so every card on the Overview and on a group's page),
`TopRow`, `LegendItem`, `StackSidebarItem` and the GPU page's *Detailed
Statistics* row.

### Decision

| Option | For | Against |
|---|---|---|
| **The hand on non-button click targets** | Says "this opens something" where nothing else does | A rule to keep: new click targets call `clickable()` |
| The hand on every button too | One rule | Unlike GNOME; buttons already look pressable |

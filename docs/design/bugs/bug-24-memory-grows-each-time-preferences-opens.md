# Bug 24: Memory grows each time Preferences opens

Plan: [plan/bugs/bug-24-memory-grows-each-time-preferences-opens.md](../../plan/bugs/bug-24-memory-grows-each-time-preferences-opens.md)

*Fixed.* A closed dialog stayed alive because the callbacks it gave GTK
refer back to it, and GTK holds them out of sight of Python's collector.
All of them now go through the dialog's `Connections` (and `_draws` for
drawing functions), taken back on `closed`:

```mermaid
flowchart LR
    D["PreferencesDialog"] -->|"rows, factories, swatches"| C["callbacks held by GTK (C)"]
    C -->|"refer to"| D
    X["closed → _let_go()"] -.->|"disconnect all, draw funcs to None"| C
```

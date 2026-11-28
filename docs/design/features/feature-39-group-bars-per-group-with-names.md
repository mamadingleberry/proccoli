# Feature 39: Group bars per group, with names

Plan: [plan/features/feature-39-group-bars-per-group-with-names.md](../../plan/features/feature-39-group-bars-per-group-with-names.md)

*Built.*

```mermaid
flowchart LR
    A["sidebar-collapsed-meters<br/>(every group)"] --> S{"group's bars shown?"}
    H["sidebar-group-bars-hidden<br/>(this group off)"] --> S
    S --> B["a bar per device with a percentage<br/>(none for network connections)"]
    N["sidebar-group-bar-names-hidden"] --> L["the device's name above its bar"]
```

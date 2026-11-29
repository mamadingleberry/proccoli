# Feature 35: Optional sidebar groups

Plan: [plan/features/feature-35-optional-sidebar-groups.md](../../plan/features/feature-35-optional-sidebar-groups.md)

*Built.* Which kinds group is a setting, `sidebar-grouped-kinds`. Feature
18 already nests a device only under a group entry that's in the sidebar,
so a kind turned off simply has no group page, and its devices stay where
the group was, top-level. Details in [§9.2](../09.2-window-behaviour.md).

```mermaid
flowchart LR
    P["Preferences → Sidebar → Groups<br/>(a switch per kind)"] --> S["sidebar-grouped-kinds<br/>(gpu, drive, network, battery)"]
    S --> W["MainWindow._sync_groups"]
    W --> G["sidebar_groups.group_for(kind, grouped)"]
    G -->|"kind on"| N["group page + nested devices"]
    G -->|"kind off"| T["no group page: devices top-level, in place"]
```

# Feature 42: A group's only device shown on its own

Plan: [plan/features/feature-42-a-group-s-only-device-on-its-own.md](../../plan/features/feature-42-a-group-s-only-device-on-its-own.md)

*Built.* A kind's group page exists when `forms_group(members, single)`
says so: from two devices, or from one with *Group a Single Device*
(`sidebar-group-single-devices`). `MainWindow._sync_groups` counts each
kind's devices and adds or removes the group page. Nothing else changes:
the sidebar nests a device only under a group entry that's there
([Feature 35](feature-35-optional-sidebar-groups.md) made it so), so a
lone device is top-level where its group was.

```mermaid
flowchart LR
    A["device added or removed,<br/>or a setting changed"] --> S["_sync_groups"]
    S --> K{"kind turned on?<br/>(sidebar-grouped-kinds)"}
    K -->|no| N["no group page"]
    K -->|yes| F{"forms_group(members, single)"}
    F -->|"members ≥ 2, or ≥ 1 with single"| G["group page: devices nested"]
    F -->|otherwise| N
    N --> T["devices top-level, where the group was"]
```

## Decision: a single device on its own by default

**Status:** accepted (2026-11-29). Changes [Feature 18](feature-18-overview-pages-for-groups-of-devices.md)'s "always group".

**Context:** asked for: a group of one adds an entry and an indent for
nothing to compare. Feature 18 chose to group always so the sidebar
doesn't move when a second device turns up.

**Decision:** group from two devices; *Group a Single Device* brings the
old behaviour back.

| Option | For | Against |
|---|---|---|
| **From two, with a switch for one** | No group of one; the old way still there | The sidebar changes when a second drive is plugged in |
| Always (Feature 18) | Nothing moves | A group entry and page for one device |
| From two, no switch | Simplest | No way back for those who liked it |

**Consequences:** plugging in a second drive moves the first under a new
*Drives* group; unplugging it moves it back. A collapsed group's state
is kept by its ID, so it comes back collapsed.

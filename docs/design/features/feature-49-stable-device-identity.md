# Feature 49: Stable device identity

Plan: [plan/features/feature-49-stable-device-identity.md](../../plan/features/feature-49-stable-device-identity.md)

*Cancelled (2026-12-03): replaced by [Feature 87](feature-87-part-identity-for-each-kind.md) and [Feature 88](feature-88-parts-and-roles-in-the-history.md), from [Spike 25](../spikes/spike-25-every-component-can-be-swapped-over-time.md).*

Device IDs are kernel names (`sda`, `eno1`, a PCI slot) that can change between boots and don't exist for every GPU. This keys devices on what identifies the hardware, and moves the history and settings over once.

```mermaid
flowchart LR
    K["kernel name: sda"] -.->|"today: the ID"| H1[("d_drive-sda")]
    S["WWN / serial"] -->|"proposed: the ID"| H2[("d_drive-&lt;wwn&gt;")]
    K -->|"shown as a detail"| UI["sidebar: 'sda'"]
```

## Decision: IDs from the hardware, kernel names for display

**Status:** proposed (2026-11-29).

**Context:** The history and settings are keyed on device IDs that can move between devices.

**Decision:** Derive IDs from stable hardware identifiers per kind, with a one-time migration of history tables and settings.

| Option | For | Against |
|---|---|---|
| **Stable hardware IDs** | The history follows the device; works without PCI | A migration; a fallback for hardware without serials |
| Keep kernel names | No work | Swapped names mix histories; no ID for platform GPUs |
| Use `/dev/disk/by-id` names as they are | Already stable | Long, and only for drives |

**Consequences:** A schema migration (Feature 53). Settings keyed on IDs get a one-time rewrite. Feature 50's GPUs fit without special cases.

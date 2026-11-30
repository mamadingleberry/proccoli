# Feature 50: ARM and other non-PCI hardware

Plan: [plan/features/feature-50-arm-and-other-non-pci-hardware.md](../../plan/features/feature-50-arm-and-other-non-pci-hardware.md)

*Open: a proposed refactor, not built.*

Proccoli finds GPUs only through PCI, names hardware from `pci.ids` and DMI, and averages one frequency over every core. On ARM those give no GPU, a processor called "Processor" and a misleading frequency. This makes discovery bus-neutral and puts platform differences in one place.

```mermaid
flowchart TB
    DRM["/sys/class/drm/cardN"] --> D{"device's bus"}
    D -->|PCI| PCI["vendor/device IDs → pci.ids"]
    D -->|platform| DT["devicetree compatible → name table"]
    PCI & DT --> G["GpuInfo(bus_id, driver, name)"]
    CF["cpufreq policies"] --> C["a frequency per cluster"]
    TZ["thermal_zone*"] --> T["temperature when no hwmon chip"]
```

## Decision: bus-neutral discovery and a platform description

**Status:** proposed (2026-11-29).

**Context:** ARM machines are a planned direction; today's discovery assumes PCI GPUs, DMI and one CPU cluster.

**Decision:** Discover GPUs by DRM driver on any bus, identify them by a bus-neutral ID, name hardware from the devicetree where there's no PCI or DMI, and report frequency per cluster.

| Option | For | Against |
|---|---|---|
| **Bus-neutral discovery, platform differences in one place** | ARM boards work; x86 unchanged | Fixtures from ARM machines needed; several drivers to learn |
| A separate ARM build | No risk to x86 | Two code bases for one program |
| Wait for users to report | No work now | ARM machines show no GPU until someone asks |

**Settled with the user (2026-11-30):** the Raspberry Pi 5 first; Raspberry Pi OS (Debian 13) and Ubuntu 24.04 for Raspberry Pi; support is *expected to work*, backed by Pi 5 fixtures and an arm64 CI run rather than a board of ours.

**Consequences:** `pci_slot` gives way to `bus_id` across the GPU code (Feature 49). The packaging stays `Architecture: all`; the vendor tools (`intel_gpu_top`, `nvidia-smi`) simply aren't found on ARM.

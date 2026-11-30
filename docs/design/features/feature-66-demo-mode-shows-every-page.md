# Feature 66: Demo mode shows every page

Plan: [plan/features/feature-66-demo-mode-shows-every-page.md](../../plan/features/feature-66-demo-mode-shows-every-page.md)

*✅ Built; in Unreleased.*

`--demo` used to show only a synthetic "Demo Device" and two GPUs, with
placeholders for Processor, Memory, Apps and Processes, because it must
never read the real system. Instead of fake pages, it now gives the real
readers a made-up computer through the existing seams.

```mermaid
flowchart LR
    C["clock"] --> D["DemoRoot<br/>/proc and /sys in memory"]
    D --> R["the real readers<br/>CpuDiscoverer, MemoryDiscoverer,<br/>DriveDiscoverer, NetworkDiscoverer,<br/>BatteryDiscoverer, ProcessMonitor"]
    S["demo_system()<br/>users, apps; no actions"] --> R
    R --> P["the real pages"]
```

### Decision

| Option | For | Against |
|---|---|---|
| **A made-up `SysRoot` for the real readers** (chosen) | Every page and dialog is the real one; one module; nothing real is read | Its files must follow the kernel's formats |
| Fake pages for the missing kinds | Simple | Shows pages that aren't Proccoli's; drifts |
| Read the real system in demo mode | Real data | Shows the person's own processes and hardware in pictures; the demo's promise broken |

### Trade-offs

Made-up PIDs may be real ones: `demo_system()` refuses every action, and
the demo has no helper.

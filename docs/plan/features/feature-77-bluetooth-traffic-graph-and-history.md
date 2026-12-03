# Feature 77: Bluetooth traffic graph and history

Design note: [design/features/feature-77-bluetooth-traffic-graph-and-history.md](../../design/features/feature-77-bluetooth-traffic-graph-and-history.md)

*✅ Built in v1.6.0.*

**Asked for (2026-12-02):** "add a spike to look into supporting Bluetooth monitoring and metrics"; [Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md) recommended a *Bluetooth* page, and the user chose it.

**Goal:** The *Bluetooth* page gets a graph of data sent and received for each adapter, kept in the history like the network's, and each device's battery level is recorded so you can see how it ran down.

**Decided:** 2026-12-02: the second part of [Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md)'s option 1, after Feature 76. Traffic is per adapter (the kernel doesn't count per device). Devices that come and go need a stable identity in the history: Feature 49, or a simple identity keyed on the device that Feature 49 can later replace.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F77.1 ✅ | The design note's options settled (device identity, what's stored, what exports show) | The design note reviewed with the user (approved 2026-12-02) |
| F77.2 ✅ | A `System` method that reads an adapter's counters (the `HCIGETDEVINFO` ioctl on a raw HCI socket: bytes, packets, errors) | Unit tests on a recorded buffer; a fake in `FakeSystem` |
| F77.3 ✅ | The recorder samples the counters each tick and stores rates and battery levels; `DESIGN_DB.md` | History tests; the database test names every new table |
| F77.4 ✅ | The page's traffic graph and battery history, on the shared chart family | A UI smoke test; screenshot scene |
| F77.5 ✅ | Exports and the Web UI don't show device addresses | Export tests |
| F77.6 ✅ | The user guide, `DESIGN_UML.md`, `DESIGN_DB.md` | `make check` |

## Found while doing it

- The 32-bit counters wrap, so the page shows rates only, no totals.
- The demo's devices had no address, so they got no key and no battery line; they now have made-up ones.
- With graphs above its rows, the page opened scrolled down: GTK put the first focus on the page's first focusable row. The window now starts the focus on the sidebar's selected entry (`StackSidebar.focus_selected`), which also keeps every other page at its top.

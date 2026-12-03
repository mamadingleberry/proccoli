# Feature 77: Bluetooth traffic graph and history

Plan: [plan/features/feature-77-bluetooth-traffic-graph-and-history.md](../../plan/features/feature-77-bluetooth-traffic-graph-and-history.md)

*Open.*

### Context

After Feature 76 the *Bluetooth* page shows state but no history.
[Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md) found that each adapter's counters (bytes and packets sent and
received, errors: what `hciconfig -a` prints) come from the
`HCIGETDEVINFO` ioctl on a raw HCI socket, which an ordinary user may
open: Python's `socket.AF_BLUETOOTH` and `fcntl.ioctl` read them. The
counters are per adapter; nothing counts per device. Device addresses
are personal data.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *To design before building* | | | |

### Decision

*Not yet: the design is decided before work starts.*

### Trade-offs

*To write with the decision.*

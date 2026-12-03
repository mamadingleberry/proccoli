# Feature 76: A Bluetooth page with its devices and batteries

Plan: [plan/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md](../../plan/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md)

*Open.*

### Context

Proccoli shows no Bluetooth at all, and a headset's battery isn't shown
anywhere: the *Batteries* group reads only `/sys/class/power_supply`.
[Spike 11](../spikes/spike-11-bluetooth-monitoring-and-metrics.md) found that BlueZ (`org.bluez` on the system bus) gives everything
this page needs without administrator rights: `Adapter1` (on, name),
`Device1` (`Connected`, `Icon` for the kind), `Battery1.Percentage` and
`MediaTransport1` (codec, state), all with change signals, so nothing
polls. Signal strength isn't available to an ordinary user.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *To design before building* | | | |

### Decision

*Not yet: the page's design is decided before work starts.*

### Trade-offs

*To write with the decision.*

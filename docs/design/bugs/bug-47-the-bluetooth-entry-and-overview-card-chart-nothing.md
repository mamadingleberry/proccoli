# Bug 47: The Bluetooth entry and Overview card chart nothing

Plan: [plan/bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md](../../plan/bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md)

*Fixed, not released yet.*

### Cause

The Overview's cards and the sidebar's entries draw the lines of
`ui/summaries.py`'s `summary_for()`, built from the monitor alone so an
entry looks the same before its page exists. Since [Feature 76](../features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md)
a Bluetooth adapter fell through to the generic branch, which charts the
`usage` line; Bluetooth records none, so the series list was empty and
the card showed no chart. [Feature 77](../features/feature-77-bluetooth-traffic-graph-and-history.md)
added `rx` and `tx` to the history and the *Bluetooth* page's *Traffic*
graphs, but not to `summary_for()`, whose comment still said Bluetooth
"graphs nothing". The user guide already said the entry charts the traffic.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 Receive and send, as Network's entry (taken)* | `summary_for()` gives Bluetooth `rx` and `tx` on one scale, from the page's floor (`BLUETOOTH_MIN_TOP`, 10 kB/s) | The same lines as the page's *Traffic* graphs; the entry's text (devices connected, lowest battery) is unchanged | The battery is the meter but not the chart |
| 2 The lowest battery's line | Chart what the meter shows | One meaning per entry | Which device is lowest changes; each device's own entry charts its battery already ([Feature 80](../features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md)) |

### Decision

Option 1: what the guide already says, and the device entries beneath
it chart the batteries.

### The fix

`summary_for()` has a Bluetooth branch: `rx` and `tx` as the series,
`max_value` from `network_top(None, max(BLUETOOTH_MIN_TOP, peak))`,
`max_unit` "B/s", and the snapshot's usage, text and detail as before.
`BLUETOOTH_MIN_TOP` moved from `ui/pages/bluetooth.py` to
`ui/summaries.py`, so the page and the entry share one floor.

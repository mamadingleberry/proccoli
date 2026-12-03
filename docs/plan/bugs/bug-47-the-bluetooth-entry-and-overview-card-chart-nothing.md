# Bug 47: The Bluetooth entry and Overview card chart nothing

Design note: [design/bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md](../../design/bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md)

*Fixed, not released yet.*

**Seen (2026-12-02):** by the user: "the bluetooth overview graph shows
no data". The Overview's *Bluetooth* card, and the sidebar's *Bluetooth*
entry, had no chart, though the *Bluetooth* page graphs its traffic.

**Cause:** the entry's summary charted a `usage` line Bluetooth doesn't
record, and never the `rx` and `tx` lines it does (the design note has
the detail). Proven by the regression test below, which failed before
the fix.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B47.1 ✅ | `ui/summaries.py`: a Bluetooth branch charting receive and send on one scale; the floor shared with the page | `test_bluetooth`: `test_the_entry_and_overview_card_chart_the_traffic` |
| B47.2 ✅ | The user guide's *Devices* page: the entry's chart | `test_docs` |

## Regression test

`tests/test_bluetooth.py` `TrafficTest.test_the_entry_and_overview_card_chart_the_traffic`:
after three readings, the summary has the receive and send lines with
the latest rates, a chart, a scale of at least 10 kB/s in B/s, and the
adapter's own text. It failed before the fix (no lines), passes after.

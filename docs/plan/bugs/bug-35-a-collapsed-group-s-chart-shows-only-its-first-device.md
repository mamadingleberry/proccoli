# Bug 35: A collapsed group's chart shows only its first device

Design note: [design/bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md](../../design/bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md)

*Fixed in v1.0.0.*

**Seen (2026-11-29):** "when sidebar is in full mode, there's some
curious behavior when Sidebar Preferences has the following enabled:
Graph Type of Graph, Show Devices on Collapsed Groups, Group a Single
Device. For some reason it shows both the Graph and the Progress Bar when
Graph Type is set to Graph but then no extra Progress Bar appears when
Graph Type is set to Progress Bar."

**Cause:** a collapsed group's device bars were always progress bars,
whatever the Graph Type; and the group's own entry borrowed its first
device's chart, so in Graph mode a graph of one GPU sat under both GPUs'
bars. In Progress Bar mode the group has no percentage, so nothing
extra showed. *Group a Single Device* plays no part.

**Decided with the user:** with *Show Devices on Collapsed Groups* on,
each device's chart follows the Graph Type and the group draws none of
its own; with it off, the group's graph has every device's line.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B35.1 | `GroupPage.member_meters` gives `MemberMeter`s (summary, bar, color, name); each row in the sidebar is a `Meter` in the group's Graph Type; the group hides its own chart while they show; collapsing or turning them on refreshes the whole entry | `test_a_collapsed_groups_devices_follow_the_graph_type` (`tests/test_ui_groups.py`) |
| B35.2 | `GroupPage.sidebar_summary`: every device's main line, with `series_entries` (each device's entry color); `Graph.series_entries`, `Meter.set_series(entries=)` unshaded for several lines | `test_without_device_bars_a_groups_graph_has_every_device`; `test_lines_in_entry_colors_are_unshaded` (`tests/test_ui_widgets.py`) |
| B35.3 | `Meter` is as tall as what it shows (`vhomogeneous=False`): a bar no longer keeps a graph's height, so bars sit snug under their text | `test_a_bar_is_as_slim_as_a_bar` |

Proof: with the group summary put back to one device, B35.2's test fails;
with `vhomogeneous` back on, B35.3's fails.

**Cost:** 4.4 min; 22 model calls; 19,713 output tokens, 32,824 new input tokens, 3,153,736 cached input tokens re-read; ~$1.29 at API prices.

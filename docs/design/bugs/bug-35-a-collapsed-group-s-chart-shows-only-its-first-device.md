# Bug 35: A collapsed group's chart shows only its first device

Plan: [plan/bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md](../../plan/bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md)

*Fixed in v1.0.0.*

**Cause in the code:** `StackSidebarItem._update_member_bars` built a
`Gtk.ProgressBar` per device whatever `meter_type` was, and
`GroupPage.sidebar_summary` returned the first member's series, which the
entry's own `Meter` drew in Graph mode under those bars.

**Fix:** a member row holds a `Meter` (the entry's own widget) following
the group's `meter_type`; `MemberMeter.shows(graph)` keeps a device with a
line (graph) or a percentage (bar). While the member rows show,
`update()` doesn't want the group's meter. The group's summary carries
each member's first series and `series_entries`, so `Graph.color_for`
draws each in its device's entry color; `Meter.set_series` turns shading
off for several lines. `show_summary()` puts a summary on any meter (the
entry's and the members').

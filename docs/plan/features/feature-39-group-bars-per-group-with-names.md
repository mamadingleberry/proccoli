# Feature 39: Collapsed groups' bars per group, with device names

Design note: [design/features/feature-39-group-bars-per-group-with-names.md](../../design/features/feature-39-group-bars-per-group-with-names.md)

*✅ Built; in v0.7.0.* Follows [Feature 36](feature-36-meters-on-collapsed-groups.md).

**Asked:** "make it so the grouped sidebar progress bars are toggleable
(it appears it's only toggled at the individual entry level)"; then "The
network progress bars don't make sense and don't show any color...
maybe there shouldnt be graphs for those. Collapsed sidebar groups must
allow the user to toggle the name displaying above their corresponding
progress bars".

**Done:**

| Step | Done | Test |
|---|---|---|
| F39.1 | Each group's own switch for its bars: `sidebar-group-bars-hidden` (the groups turned off); `StackSidebar.group_bars_shown` (the option for every group, and this group's choice) and `set_group_bars` (turning one on also turns the option for every group on); the group row's menu (*Show Device Bars When Collapsed*) and its Preferences page (*Device Bars When Collapsed*) | `test_each_group_turns_its_own_bars_on_and_off`, `test_the_option_for_every_group_still_wins`, `test_a_device_has_no_bars_item`, `test_the_group_preferences_page_has_the_switch` |
| F39.2 | A device's name (its description: "Demo Intel Graphics", since every GPU is titled "GPU") above its bar, per group: `sidebar-group-bar-names-hidden`; the menu's *Show Device Names Above Bars* and the page's *Device Bars When Collapsed* / *Device Names Above Bars* | `test_names_above_the_bars_turn_on_and_off_per_group` |
| F39.3 | No bar for a device without a percentage (a network connection: two speeds, no "full"), so no uncolored bars | `test_a_network_connection_gets_no_bar` |
| F39.4 | The row menu's Move Up/Down follow groups (`sidebar_groups.can_move`), as the Preferences page already did | The group move tests |

**Cost** (with Feature 37's measurement lagging, see the summary): 8.5 min; 9 model calls; 14,614 output tokens, 18,936 new input tokens, 7,596,216 cached input tokens re-read.

# Feature 35: Sidebar groups you can turn off, per kind

Design note: [design/features/feature-35-optional-sidebar-groups.md](../../design/features/feature-35-optional-sidebar-groups.md)

*✅ Built; in v0.9.0.* Asked: "make the drop-down grouping optional
(for example, grouping vs. not grouping drives)".

**Goal:** each kind that groups ([Feature 18](feature-18-overview-pages-for-groups-of-devices.md):
GPUs, Drives, Network, Batteries) can be grouped or not. Ungrouped, its
devices are top-level entries as before Feature 18, with no group page.

**Settled:** the user asked for Feature 35 to be built ("do … 35")
without answering its two questions, so the defaults were taken:
1. *Per kind or one switch?* Per kind, as their own example (drives)
   suggests: four switches.
2. *Keep a group's collapsed state while it's off?* Kept: nothing is
   lost, and it's what the group comes back as.

| Step | Create / change | Test |
|---|---|---|
| F35.1 | `sidebar-grouped-kinds`; `group_for(kind, grouped)` gives no group for a kind turned off | `GroupedKindsTest`: a kind turned off has no group; devices keep their place in the order |
| F35.2 | Preferences → Sidebar → *Groups* switches; the window follows the setting (`_sync_groups`) | `test_a_switch_per_kind_that_groups`; `test_a_kind_can_be_left_ungrouped_and_grouped_again` (no group page, devices top-level where the group was, a shown group page moves on, back again still collapsed) |
| F35.3 | User guide (*Sidebar*), DESIGN §9.2, §11 | – |

**Found while doing it:**
- The sidebar already nests a device only under a group entry that's
  present, and `nest` leaves a device whose group is missing in place.
  So turning a kind off takes no change to the sidebar: the window just
  doesn't make that kind's group page.
- The static settings test finds keys used through constants, so
  `GROUPED_SETTING` joins its list, like `STYLE_SETTING`.

**Cost:** 4.7 min; 23 model calls; 13,750 output tokens, 34,748 new input tokens, 6,448,255 cached input tokens re-read; ~$1.84 at API prices.

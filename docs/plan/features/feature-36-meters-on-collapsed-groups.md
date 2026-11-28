# Feature 36: Each device's meter on a collapsed group

Design note: [design/features/feature-36-meters-on-collapsed-groups.md](../../design/features/feature-36-meters-on-collapsed-groups.md)

*✅ Built; in v0.7.0.* Asked: "make top-level progress bars visible/toggleable for
collapsed groupings".

**Goal:** a collapsed group ([Feature 18](feature-18-overview-pages-for-groups-of-devices.md))
still shows how busy each of its devices is: a slim progress bar per
device, in the device's entry color, on the group's row, so collapsing
saves room without hiding the readings. It can be turned off.

**Sketch:**
- The group row's details gain a column of slim bars (one per device,
  its usage, its color; hover gives the device's name and usage), shown
  only while the group is collapsed and the option is on.
- A device without a percentage (network speeds) gets a bar scaled to its
  link speed when [Feature 30](feature-30-network-graphs-scaled-to-link-speed.md)
  is built; until then, the group's total text only.
- The option: `sidebar-collapsed-meters` (on by default), Preferences →
  Sidebar → *All Entries*.

| Step | Create / change | Test |
|---|---|---|
| F36.1 | `GroupPage.member_meters()`: (name, usage, color) per device, pure | Unit: two GPUs give two bars in their colors; a device without a usage is left out |
| F36.2 | The group row's bars, shown while collapsed and the option is on; the setting | UI: collapsing *GPUs* shows two bars; the switch hides them; expanding hides them |
| F36.3 | User guide (*Sidebar*), DESIGN §9.2, §11; a screenshot scene | `make ui-test` |

**Answered with the plan's defaults (the user may change them):** progress
bars (not charts); one option for every group, on by default; the full
sidebar only (an icons-only row has no room).

**The questions were:**
1. Progress bars only, or the devices' small charts stacked?
2. One option for every group, or per group (in each group's entry
   settings)?
3. Show them in the icons-only sidebar too (as a tiny bar under the
   icon), or only in the full sidebar?

**Done:**

| Step | Done | Test |
|---|---|---|
| F36.1 | `pages/group.py`: `meter_fraction(summary)` (usage, or a network device's latest reading against its top from Feature 30) and `GroupPage.member_meters()` (page, fraction, color, hover text) | `MeterFractionTest` (no display) |
| F36.2 | The group row's `member_bars`: a slim bar per device, in its entry color, hover text its name, description and usage; shown while collapsed, the option on, the sidebar full; `sidebar-collapsed-meters` (Preferences → Sidebar → *Show Devices on Collapsed Groups*) | `test_a_collapsed_group_shows_a_bar_per_device`: two GPUs give two bars in their colors; the option hides them; expanding hides them |
| F36.3 | User guide (*Sidebar*), §9.2, §11; screenshot scene `sidebar-group-collapsed` | `make screenshots` |

**Changed while doing it:** network devices got a bar too (their traffic
against the link speed). *(Superseded by [Feature 39](feature-39-group-bars-per-group-with-names.md):
the user found those bars meaningless and uncolored; only devices with a
percentage get one.)*

**Cost:** 6.3 min; 10 model calls; 7,989 output tokens, 12,148 new input tokens, 7,630,957 cached input tokens re-read.

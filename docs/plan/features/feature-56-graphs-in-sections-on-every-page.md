# Feature 56: Graphs in sections on every page

Design note: [design/features/feature-56-graphs-in-sections-on-every-page.md](../../design/features/feature-56-graphs-in-sections-on-every-page.md)

*✅ Built; in v0.9.0.*

**Asked for (2026-11-29):** "I want a new feature that groups the graphs
into logical sections in each pane. this should including any new
abstractions/refactoring to make the groupings a standard building block
of panes. So for example in Overview, main system graphs Processor Memory
and Battery (when applicable) should be in a logical group with some sort
of background container block or something, Wifi and Ethernet should be
in their own group, Drives should be their own group, and GPUs should be
their own group. Feel free to change these groupings as you see fit [...]
This must be applied to ever pane"

**Goal:** every page shows its graphs in titled blocks of related
graphs, built from one widget, so pages look alike and new pages get it
for free.

**Decisions (made while building; the user can change them):**

- **Overview sections:** *System* (Processor, Memory, Battery),
  *Graphics* (GPUs), *Storage* (drives), *Network* (every connection,
  Wi-Fi and wired together), and *Demo Devices* in demo mode. Sections
  follow the sidebar's order, so moving an entry moves its card within
  its section, or its section with it.
- **Small sections share a band** side by side (Graphics, Storage and
  Network with one device each), so a laptop's Overview is two bands, not
  four; every card keeps one chart height.
- **Totals in the header:** Storage and Network show their total reads
  and writes, or download and upload, once there are two devices.
- **A sidebar group's page** is one section named like the group, with
  its total.
- **Device pages:** Processor *Usage*, *Sensors*; Memory *Usage*; GPU
  *Activity*, *Memory*, *Power and Temperature*; Drive *Activity*,
  *Transfer*; Network *Traffic*; Battery *Charge*, *Power*; Demo
  *Activity*, *Transfer*, *Statistics*; then *Properties*. Graphs come
  before plain readings, so they still share the page's height.
- **GPU Details tabs:** *Activity*, *Memory*, *Clocks and Power*,
  *Cooling* (NVIDIA, AMD); Intel *Activity*, *Clocks and Power*,
  *Memory*.
- The Apps and Processes pages have tables, not graphs, and are left as
  they are.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F56.1 | `ui/sections.py`: `SectionSpec`, `section_for`, `sections_of`, `totals_for`; the group page's `TOTALS` and `total_text` moved here | `tests/test_sections.py`: `SectionOfKindTest`, `SectionTotalsTest` |
| F56.2 | `ui/layout.py`: `pack_sections`, `band_rows`, `block_width`, `section_card_width`, `SectionChrome`, `plan_sections`; `plan_grid` becomes one section with no chrome | `PackSectionsTest`, `PlanSectionsTest` (one section without chrome equals the old grid); `tests/test_layout.py` unchanged |
| F56.3 | `ui/widgets/section.py`: `Section`, `ListSection`, `CardSection`, `SectionGrid`; `.section-block` CSS | `SectionWidgetTest` |
| F56.4 | The Overview and group pages on `CardSection`s in a `SectionGrid`, totals in the header | `OverviewSectionsTest`; `tests/test_overview.py` updated for the section chrome |
| F56.5 | Device pages: `ScrollingPage.add_section` replaces `add_group`; each page's sections; the fitter keeps the last graph's block in view | `DevicePagesInSectionsTest`; `tests/test_ui_shell.py` |
| F56.6 | GPU Details: `ChartCard.section`, `ChartSection`, `ChartGrid` lays out blocks (`GridItem.graphs`); each backend names its sections | `AmdgpuDetailsViewTest.test_cards_are_in_sections`; `tests/test_chart_grid.py` unchanged |
| F56.7 | Docs, screenshots | `make check`, `make screenshots` |

## Found while doing it

- `Adw.Clamp` gives its child no more than the child's natural width,
  so `SectionGrid` asks for the widest page as its natural width; its
  minimum stays one card's, so the window can still narrow.
- `Gtk.Widget.get_width()` leaves out CSS padding and border, so a
  section's chrome is measured from `measure()` instead.
- A section header costs about 55 px. On the 1024 × 768 test screen,
  six devices in four sections on two columns no longer leave the busiest
  tables room, and four cards in one portrait column no longer fit; the
  tests now check those cases without the sidebar and with three cards.
  The AMD Details tab's eight charts scroll a little at 768 px.
- A `FlowBox` rounds its cells down, some by one more pixel: the plan
  now takes the card width in whole pixels.

**Cost:** 34 min; 95 model calls; 106,216 output tokens, 214,703 new input tokens, 19,571,977 cached input tokens re-read; ~$7.76 at API prices.

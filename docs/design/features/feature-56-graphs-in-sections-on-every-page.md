# Feature 56: Graphs in sections on every page

Plan: [plan/features/feature-56-graphs-in-sections-on-every-page.md](../../plan/features/feature-56-graphs-in-sections-on-every-page.md)

*✅ Built; in v0.9.0.*

Every page groups its graphs into **sections**: titled blocks on a
tinted background, one widget family in `ui/widgets/section.py`, with
which section a device belongs in decided in the display-free
`ui/sections.py`.

```mermaid
classDiagram
    class Section {
        +title
        +set_summary(text)
        +set_description(text)
        +set_body(widget)
        +chrome(width) (w, h)
    }
    class ListSection { +add(row) +remove(row) }
    class CardSection { +flow: FlowBox +place(card, i) +take(card) +set_span(n) }
    class ChartSection { +set_cards(cards) +floor(width) +graph_count }
    class SectionGrid { +set_sections(list) +set_columns(n) +layout(width) }
    class ChartGrid
    Section <|-- ListSection
    Section <|-- CardSection
    Section <|-- ChartSection
    SectionGrid o-- CardSection
    ChartGrid o-- ChartSection
    DevicePage ..> ListSection : add_section
    OverviewPage o-- SectionGrid
    OverviewPage ..> sections : sections_of, totals_for
    ChartGridView o-- ChartGrid
```

- **`ListSection`**: a device page's rows in a boxed list
  (`ScrollingPage.add_section`, replacing `add_group`).
- **`CardSection`**: the Overview's and a group page's cards, in a
  homogeneous `FlowBox`.
- **`ChartSection`**: GPU Details cards stacked in a column; `ChartGrid`
  places the blocks as it placed cards.
- **`SectionGrid`**: the Overview's blocks on a grid of columns.

## Placing the Overview's sections

`layout.pack_sections(counts, columns)` puts each section in a block:
one with as many cards as there are columns, or more, takes whole bands;
smaller ones sit side by side, each as wide as its cards, while the band
has room. `plan_sections` is the old `plan_grid` over those bands: every
card keeps one chart height, and each band adds its header and padding
(`SectionChrome`, measured from the blocks). `plan_grid` is now
`plan_sections` with one section and no chrome, so its tests hold.

```mermaid
flowchart LR
    A["sync(entries)"] --> B["sections_of: System, Graphics, Storage, Network"]
    B --> C["CardSection per section"]
    C --> D["SectionGrid.set_sections"]
    E["fit(width, height)"] --> F["plan_sections(counts, width, area, chrome, SectionChrome)"]
    F --> G["SectionGrid.set_columns → pack_sections → each FlowBox's span"]
    F --> H["every card's chart height"]
```

### Context

The Overview was one grid of cards; device pages were Adwaita preference
groups; the GPU Details tabs were loose cards. Nothing said which graphs
belong together, and each page did it its own way.

### Options

| Option | How | For | Against |
|---|---|---|---|
| Keep `Adw.PreferencesGroup` titles | Titles only, no block | No new widget | No container; nothing for the Overview's cards or the Details tabs |
| One `FlowBox` per section, stacked | Each section on its own rows | Simple | A section of one card wastes most of a row; a laptop's Overview takes four rows |
| **A `Section` family and a packing grid** | One block widget, three bodies; small sections side by side | One building block everywhere; compact Overview | A custom layout widget; each header costs height |

### Decision

The `Section` family with `SectionGrid` and `pack_sections`. The block
is plain CSS (`.section-block`: a faint tint of the text color and a
faint border, so it follows every theme and still shows in high
contrast).

### Trade-offs

- Each band's header takes about 55 px: on short windows the Overview's
  charts are smaller, and the busiest tables go below the fold sooner.
- A section of one kind shows a total only from two devices: one
  device's card already says it.

## Device pages

`DevicePage.fit` counts everything down to the last graph's row; when
that row ends its section, it counts the block's bottom padding too
(`_fitted_area`), so the page still fits without scrolling. Graphs come
before plain readings in each page's sections so they share the height.

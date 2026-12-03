# Design system

Proccoli's look is libadwaita's, plus a small layer of its own: chart
palettes and tinted styles (pure data in the library's `mamadingleberry_app.core.palette`
and `mamadingleberry_app.core.styles`), a `Theme` that resolves them for the current
light or dark style (`mamadingleberry_app.ui.theme`), a little application CSS
(`ui/style.py`, loaded by the library's `mamadingleberry_app.ui.style`), and graphs drawn with Cairo (`ui/widgets/graph.py`).
This page lists the tokens, sizes, components and wording rules that
code uses today, with the checks that hold them; how the theme is wired
is in [Appearance](09.3-appearance.md), and the widgets themselves in
[Widgets](09.1-widgets.md).

The same things are also described in [Appearance](09.3-appearance.md),
the user guide's [Preferences](../user-guide/preferences.md) and
[Accessibility](../user-guide/accessibility.md) pages, and the About
dialog's acknowledgements (`src/proccoli/ui/about_text.py`): a change
updates them together.

## Color tokens

### How colors are resolved

```mermaid
flowchart LR
    S[color-scheme setting] --> Style --> Surfaces[libadwaita surface colors]
    P[palette setting] --> Palette --> Series[series colors]
    A[desktop accent] --> Series
    Series --> Accent[app accent: switches, bars, selections]
    Series --> Entries[sidebar entry colors + shades]
    Accent --> Offline[offline dither color]
```

- **Series colors** come from the palette's light or dark variant; with
  *System* the desktop's accent is the first series and palette steps
  closer than 0.3 (RGB distance) to it are dropped (`palette_without`).
- **Accent:** the first series color. *System* keeps the desktop's
  accent (libadwaita < 1.6: Adwaita blue `#3584e4`, `DEFAULT_ACCENT`);
  any other palette overrides `--accent-bg-color` and `@define-color
  accent_bg_color` / `accent_color` (`Theme.accent_css`).
- **Sidebar entries** get the palette's colors in order, then the same
  colors mixed 45 % to white, 35 % to black, 70 % to white, 60 % to black
  (`entry_colors`); a second series (network send) is the entry's color
  mixed 45 % towards the surface (`secondary`).

### Default palette: System

Contrast is WCAG, against the plot background a line sits on: Adwaita's
view color plus the graph's 6 % foreground tint, about `#f3f3f3` (light)
and `#2c2c2c` (dark). Colors are listed in series order after the accent.

| Light | Contrast | Dark | Contrast | Job |
|---|---|---|---|---|
| desktop accent (`#3584e4`) | 3.4 | desktop accent (`#3584e4`) | 3.7 | 1st series, accent |
| `#cd5025` | 4.0 | `#db562e` | 3.6 | 2nd series |
| `#189e6e` | 3.1 | `#239b62` | 3.9 | 3rd series |
| `#ba7e00` | 3.1 | `#cb8707` | 4.7 | 4th series |
| `#e25c93` | 3.1 | `#d75087` | 3.6 | 5th series |
| `#007800` | 5.1 | `#51ce3e` | 6.8 | 6th series |
| `#6250d6` (dropped beside a blue accent) | 5.2 | `#ad9eff` | 6.1 | 7th series |
| `#e34948` | 3.6 | `#fe8280` | 5.8 | last series |

Color blindness (Machado et al. 2009, full severity, CIE76 delta E
between any two series, with the Adwaita blue accent): at least
11 in light and 13 in dark, with typical vision and with protanopia,
deuteranopia or tritanopia (closest: `#189e6e` and `#e25c93` in light, `#239b62`
and `#d75087` in dark, both with deuteranopia). Adjacent series stay
17 or more apart. The library's `tests/test_palette.py` checks both rules: every
System line at 3:1 or more on its plot background, and every two series
at least 10 apart (also in the five color-blind palettes).

### Okabe–Ito (Color-Blind Safe)

| Light | Contrast | Dark | Contrast | Job |
|---|---|---|---|---|
| `#0072b2` | 4.7 | `#56b4e9` | 6.1 | 1st series, accent |
| `#d55e00` | 3.5 | `#e69f00` | 6.2 | 2nd series |
| `#009e73` | 3.1 | `#009e73` | 4.1 | 3rd series |
| `#e69f00` | 2.0 | `#f0e442` | 10.6 | 4th series |
| `#cc79a7` | 2.8 | `#cc79a7` | 4.6 | 5th series |
| `#56b4e9` | 2.1 | `#d55e00` | 3.6 | 6th series |

Color blindness, same method: any two series at least 21 (protanopia),
17 (deuteranopia) and 16 (tritanopia) apart, light and dark. The other
four safe palettes (Tol Bright, Vibrant, Muted, Viridis) measure 11 or
more for every pair.

### The other palettes

21 palettes in all, each with a light and a dark variant of 6 to 10
colors starting with a blue, defined in `PALETTES` in
the library's `mamadingleberry_app.core.palette`: System; five color-blind safe (Okabe–Ito,
Tol Bright, Tol Vibrant, Tol Muted, Viridis), listed first; four data
visualization sets (Tableau 10, Matplotlib, ColorBrewer Set 1 and
Dark 2); four editor themes (Catppuccin, Gruvbox, One, Tokyo Night); seven
terminal schemes (GNOME, Tango, Solarized, Linux Console, XTerm, Rxvt,
Nord), normal colors on light, bright on dark. Colors are the published
ones; only the order changes.

### Surfaces and other tokens

| Token | Value | Job |
|---|---|---|
| Style surfaces | 22 tinted styles in `STYLES`, `core/styles.py` | window, view, header bar, sidebar, card, popover and dialog backgrounds, one text color |
| Style text contrast | lowest 8.5:1 (Gruvbox Light), High Contrast 18.4 / 17.4 | text on every surface of every style |
| Graph background | foreground at 6 % | an empty graph still reads as a graph |
| Graph grid | foreground at 12 %, hairline | 4 rows; 6 columns (pane), 3 (small) |
| Area fill | series color at 22 % | the shaded area under each line |
| *No Data* stripes | grays `(0.70, 0.88)` at 0.55 light, `(0.32, 0.44)` at 0.6 dark, 4 device px | default mark for stretches with no data |
| Offline dither | accent mixed 80 % to black, alpha 0.4 light / 0.75 dark, 2×2 checker | the *Labelled* No Data style |
| Hover line, axis ticks | foreground at 45 % | the hover's time line, axes |
| Section block | foreground at 3.5 %, border at 7 % | a page's related graphs in one block |
| Legend, hidden series | swatch at 25 %, labels at 50 % | a series turned off |
| `.legend-off` | opacity 0.45 | legend entries that are off |

### The logo

Drawn by `packaging/make-logo.py` (see [Appearance](09.3-appearance.md)); the stalk is `#b8dc84` → `#8cbf5a`:

| Color | Job | Contrast on the dial (`#232a3a` to `#11151e`) |
|---|---|---|
| `#7d9bff` `#b8b4ff` `#ffe1a0` `#ffc23d`; `#9db0ff` | the scale, cool to warm; the sparkline | 5.5 to 11.3 |
| `#4fe08a` `#26a85f` `#16854a`, `#0f6b3c` | the crown's greens, its underside | 3.1 to 6.0 (mid, dark) |
| `#f0f3f7` | ticks, the pivot's cap | 12.9 or more |

## Checks

| What | Where | Rule |
|---|---|---|
| Style text contrast | the library's `tests/test_styles.py`, `test_text_is_readable_on_every_surface` | 7:1 or better on every surface |
| High contrast styles | the library's `tests/test_styles.py` | black on white, white on black |
| Palette colors show | the library's `tests/test_palette.py`, `test_colors_show_on_their_surface` | luminance below 0.8 on light, above 0.04 on dark |
| Okabe–Ito is the published set | the library's `tests/test_palette.py` | every color is one of Okabe and Ito's seven (black left out) |
| Safe palettes first | the library's `tests/test_palette.py` | the five come right after System |
| Logo and color blindness | `tests/test_packaging.py`, `test_colors_stay_apart_with_color_blindness` | scale and sparkline at least delta E 20 from the greens, Machado protanopia, deuteranopia, tritanopia |
| Every style and palette offered | `tests/test_theme.py`, `SchemaTest` | the schema's choices are the library's ids, in order |
| Color is never the only sign | design rule | every line named in the legend and the hover box, every bar has its percentage |

The palette contrast and color-blindness numbers above were measured
for this page with the same formulas; no test enforces them.

## Typography

libadwaita's font and type classes; Proccoli sets no font of its own
except in graphs.

| Use | Class or font |
|---|---|
| Group and graph titles; larger titles | `heading`; `title-2`, `title-4` |
| Legend names; small values | `caption-heading`; `caption` |
| Every changing number | `numeric` (tabular figures, so digits don't jump) |
| Secondary text | `dim-label` |
| Graph axis and *No Data* labels | Pango `Sans 8` (pane graphs), `Sans 7` (small graphs) |

## Spacing and sizes

| Thing | Value | Where |
|---|---|---|
| Spacing between boxes | 12 most, then 6 and 8; 18 and 24 for page margins | throughout `ui/` |
| Section blocks | 12 apart, 8 between header and body, padding 12, radius 14 (GPU grid: 6, 12) | `widgets/section.py`, `style.py` |
| Pane graph | min height 120, radius 8, line 2.0 | `STYLE_METRICS`, `graph.py` |
| Small graph | min height 36, radius 6, line 1.5 | `STYLE_METRICS`, `graph.py` |
| Sidebar meter | 36 (52 with time labels); slim progress bar 5 px | `widgets/meter.py`, `style.py` |
| Chart cards | floor 64 (56 compact) | `widgets/chart_card.py` |
| Chart grid | aims at height = 0.5 × width, up to 4 columns, 80 minimum | `mamadingleberry_app.ui.layout` |
| Content | at most 1600 wide | `mamadingleberry_app.ui.layout` |
| Legend swatch | 12 | `widgets/legend.py` |
| Icons-only sidebar | 56 wide at least | `ui/sidebar_style.py` |
| Breakpoints | icons beside the content under 780 sp; folded overlay under 400 sp | `ui/sidebar_style.py` |
| Hairlines | one device pixel, snapped to the pixel grid | `snap_to_device`, `graph.py` |
| `.compact` | section padding 4, legend padding 6 | `style.py` |

## Icons and the logo

- **App icon:** `data/icons/hicolor/scalable/apps/io.github.mamadingleberry.Proccoli.svg`,
  written by `packaging/make-logo.py` (a gauge whose needle is a broccoli);
  `packaging/render-icons.py` renders the PNGs at 16 to 512 px; `make icons`
  runs both. Tests check the SVG is the script's exact output, stays on
  the canvas and matches the PNGs. The logo is also the main menu button
  (`.app-logo`).
- **Own symbolic icons** (`data/icons/hicolor/symbolic/apps/`): overview,
  processor, memory, GPU, and the missing-app puzzle piece shown when an
  app has no icon (`widgets/app_icon.py`).
- **Everything else** is a standard `*-symbolic` icon from the icon theme
  (for example `computer-symbolic`, `network-wired-symbolic`,
  `drive-harddisk-solidstate-symbolic`, `view-more-symbolic`).

## Components

libadwaita's widgets, used as the HIG intends: `Adw.ActionRow`,
`SwitchRow`, `ComboRow`, `SpinRow`, `ExpanderRow` in `PreferencesGroup`s;
`ToolbarView` and `HeaderBar`; `OverlaySplitView` and `Breakpoint`s;
`StatusPage`, `Banner`, `Toast`, `AlertDialog`, `AboutDialog`. Buttons use
`suggested-action`, `destructive-action`, `flat`, `pill` and `circular`.
Proccoli's own, in `ui/widgets/` ([Widgets](09.1-widgets.md)):

| Component | States |
|---|---|
| `Graph` (`PaneGraph`, `SidebarGraph`) | data; no data (stripes, labelled dither, or nothing, per *No Data*); hidden series; axes and grid on or off; hover (time line, dots, value box) |
| `Meter` | graph or slim progress bar (crossfade between them) |
| `Legend` items | shown; hidden (dimmed, toggled by click; right-click shows only that one) |
| `Section` | a titled block of related graphs; compact |
| `ChartCard`, `ChartGrid` | the Overview's and GPU Details' cards; *No Data* when empty |
| `TopTable` | rows with an app icon or the missing-app piece; *Waiting for data…* when empty |
| Sidebar entries | full; icons only (name, description and usage in the tooltip); colored progress bar per entry (`.entry-color-<i>`) |

## Motion

Little, and only libadwaita's own: the `Meter`'s crossfade between bar
and graph (with size interpolation), banners revealing, toasts, split
views and dialogs. Graphs don't animate; they redraw on each reading and
on every theme change. With animations turned off on the desktop,
libadwaita drops these too.

## Wording in the UI

| Rule | Example |
|---|---|
| Title case (GNOME HIG) for headings, buttons, group, row and page titles, dialog headings | *Custom Time Range*, *Delete History?*, *Try Again*, *Information Columns* |
| Sentence case for descriptions, subtitles and check boxes | "Apps and Processes always stay at the top" |
| American spelling | "color", "gray" |
| An ellipsis when a button opens a dialog | *Export…*, *Delete History…* |
| A question for a confirming dialog's heading | *Record from Boot?* |
| Say what happened and what to do next; empty states say why | *Waiting for data…*, *No Devices Yet* |
| The app's names for things, italic in docs | *Lightweight Mode*, *Icons Only*, *No Data* |

The whole voice, with examples, is in [VOICE.md](../../VOICE.md); this table is its UI part.

# Preferences

[User guide](../USER-GUIDE.md) › Preferences

Open with F2 (or Ctrl+,) or from the main menu. Six pages, chosen at the
bottom; the search button finds any setting.

## Appearance

| Light | Dark |
|---|---|
| ![Preferences, Appearance (light)](../screenshots/preferences-appearance-light.png) | ![Preferences, Appearance (dark)](../screenshots/preferences-appearance-dark.png) |

- *Style:* style and color palette. Styles: *Follow System*, *Light*,
  *Dark*; light tints (*Sand*, *Sky*, *Mint*, *Rose*, *Lavender*,
  *Paper*, *Solarized Light*, *Gruvbox Light*, *Catppuccin Latte*, *High
  Contrast Light*); dark tints (*Twilight*, *Midnight*, *Nord*,
  *Dracula*, *Gruvbox Dark*, *Solarized Dark*, *Catppuccin Mocha*, *Tokyo
  Night*, *Forest*, *Ember*, *Black*, *High Contrast Dark*). Palettes for
  the charts: *System* (your desktop's accent color first); five made to
  stay distinguishable with color blindness (*Okabe–Ito*, *Tol Bright*,
  *Tol Vibrant*, *Tol Muted*, *Viridis*; see
  [Accessibility](accessibility.md)); data-visualization sets (*Tableau
  10*, *Matplotlib*, *ColorBrewer Set 1* and *Dark 2*); editor themes
  (*Catppuccin*, *Gruvbox*, *One*, *Tokyo Night*); and terminal schemes
  (*GNOME*, *Tango*, *Solarized*, *Linux Console*, *XTerm*, *Rxvt*,
  *Nord*).
- *Graphs:* axes, grids, *Graph Time Range* (30 seconds to a day, or
  *Custom…*, 10 seconds to 30 days), and *No Data* (how parts of a chart
  with nothing to show are marked:
  [Charts](charts-and-history.md#no-data)).
- *Units:* data units, network speeds in bits, temperature unit.

## Sidebar

| Light | Dark |
|---|---|
| ![Preferences, Sidebar (light)](../screenshots/preferences-sidebar-light.png) | ![Preferences, Sidebar (dark)](../screenshots/preferences-sidebar-dark.png) |

Its *Style*: *Full*, *Icons Only* or *Hidden*, as in the main menu (no
*Full* in Lightweight Mode); the *Graph Type* (an area chart or a
progress bar); *Groups* (which kinds are grouped, *Group a Single
Device*, *Show Devices on Collapsed Groups*); and for each entry what it
shows, where it sits, and its own *Graph Type* if it should differ from
the rest (*Default* follows the one for all entries).

## Tables

| Light | Dark |
|---|---|
| ![Preferences, Tables (light)](../screenshots/preferences-tables-light.png) | ![Preferences, Tables (dark)](../screenshots/preferences-tables-dark.png) |

*Normalize Processor Usage* (on, each app's or process's processor use is
its share of the whole processor, so the column adds up to the total;
off, one fully busy core is 100 %, as in `top`), *Show Niceness Values*,
and which columns *Apps* and *Processes* show (each list opens in place).

## Recording

| Light | Dark |
|---|---|
| ![Preferences, Recording (light)](../screenshots/preferences-recording-light.png) | ![Preferences, Recording (dark)](../screenshots/preferences-recording-dark.png) |

- *History:* keep a history of every reading (on by default), how many
  hours every reading is kept, the most it may take on disk (512 MiB by
  default).
- *In the Background:* *Start at Boot*, to record before you log in and
  after you log out too. While you're logged in, the recorder always
  runs; opening Proccoli starts it if it was stopped.
- *Exports:* whether exports include network cards' hardware addresses
  (off by default).
- *Status and Actions:* since when it's been recording, how much the
  history takes now with *Delete History…*, and *Export…*.

## Devices

| Light | Dark |
|---|---|
| ![Preferences, Devices (light)](../screenshots/preferences-devices-light.png) | ![Preferences, Devices (dark)](../screenshots/preferences-devices-dark.png) |

Whether to list virtual drives and network connections; detailed GPU
statistics on or off per graphics card, and how often `intel_gpu_top`
takes a reading (how much time their charts show is the *Graph Time
Range*).

## System

| Light | Dark |
|---|---|
| ![Preferences, System (light)](../screenshots/preferences-system-light.png) | ![Preferences, System (dark)](../screenshots/preferences-system-dark.png) |

- *Memory Use:* *Lightweight Mode* ([Lightweight Mode](lightweight-mode.md)).
- *Readings:* *Update Interval* (how often Proccoli takes readings: every
  1, 2, 3, 5 or 10 seconds; 1 by default).
- *Administrator Rights:* whether to offer them at start-up
  ([Administrator rights](devices.md#administrator-rights)).
- *Diagnostics:* the log's detail level and size, with a button to open
  its folder.

With the [machine recorder](files-and-privacy.md#recording-for-the-whole-machine),
the settings it fixes (its update interval and history limits) show
greyed out with a padlock.

# Lightweight Mode

[User guide](../USER-GUIDE.md) › Lightweight Mode

For older machines, or to leave Proccoli running all day: Preferences →
*System* → *Memory Use* → *Lightweight Mode*, then *Restart Now* (or
start it once with `proccoli-gui --lightweight`). Proccoli then uses less
than half the memory and processor time of the full window. It has three
pages: the *Overview*, *Apps* and *Processes*. Every device's readings are
still there, on the Overview; turn the mode off to open a device's own
page.

## What's different

| | Full window | Lightweight Mode |
|---|---|---|
| **Pages** | The Overview, Apps, Processes and a page per device; built at start, kept | The Overview, Apps and Processes only; built when you open them, let go a minute after you leave |
| **Overview** | Charts fitted to the window, with axes; the ten busiest apps and processes, with icons; click a device to open its page | Every device's readings with a small chart; the five busiest apps and processes, without icons; devices don't open a page |
| **Device pages** | Every chart | None: each device's readings are on the Overview |
| **Sidebar** | *Full*, *Icons Only* or *Hidden*; each entry's graph as you choose | *Full*, *Icons Only* or *Hidden*, with three entries; progress bars only |
| **Charts** | Any range up to 30 days, axes and grids as you choose; the toolbar | At most a minute, no axes or grids, no toolbar |
| **Apps and Processes** | Every column you choose, with app icons | Name, ID, processor and memory, without icons |
| **GPU details** | *Details* and *Processes* tabs, from the card's tools | Not started |
| **Style and colors** | Any style and palette | The desktop's own style and accent color |
| **Drawing** | With the graphics card (OpenGL) | In software (Cairo): far less memory |
| **Log** | Any level | Warnings and errors only |

Your own choices for all of these are kept and come back when you turn
the mode off. Preferences says so at the top of each page that has some,
and shows them grayed out with a padlock (point at it for why); its
*Lightweight Mode* switch shows the mode Proccoli is running in; flip it
and *Restart Now* to change.

## Side by side

The pictures in Lightweight Mode use your desktop's light or dark style,
since the mode doesn't apply its own.

**The Overview:**

| Full | Lightweight |
|---|---|
| ![The Overview, full](../screenshots/overview-light.png) | ![The Overview, Lightweight Mode](../screenshots/lightweight-overview-light.png) |

**Processes,** with the *Full* sidebar: Lightweight Mode's three pages,
with progress bars:

| Full | Lightweight |
|---|---|
| ![Processes, full](../screenshots/processes-light.png) | ![Processes, Lightweight Mode](../screenshots/lightweight-processes-light.png) |

**Preferences:** the notice at the top, and settings the mode fixes with
a padlock:

| Full | Lightweight |
|---|---|
| ![Preferences, System, full](../screenshots/preferences-system-light.png) | ![Preferences, System, Lightweight Mode](../screenshots/lightweight-preferences-light.png) |

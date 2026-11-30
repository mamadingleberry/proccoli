# Lightweight Mode

[User guide](../USER-GUIDE.md) › Lightweight Mode

For older machines, or to leave Proccoli running all day: Preferences →
*System* → *Memory Use* → *Lightweight Mode*, then *Restart Now* (or
start it once with `proccoli-gui --lightweight`). Proccoli then uses less
than half the memory and processor time of the full window. Everything
is still there; what changes is how much is drawn and kept at once.

## What's different

| | Full window | Lightweight Mode |
|---|---|---|
| **Pages** | Built at start, kept | Built when you open them, let go a minute after you leave |
| **Overview** | Charts fitted to the window, with axes; the ten busiest apps and processes, with icons | Every device's readings with a small chart; the five busiest apps and processes, without icons |
| **Device pages** | Every chart | The main chart; the others show their figures as text |
| **Processor** | Total, or a line per core with a legend | Total only |
| **Sidebar** | *Full*, *Icons Only* or *Hidden* | *Icons Only* or *Hidden*: the charts are on the Overview, in one place |
| **Charts** | Any range up to 30 days, axes and grids as you choose; the toolbar | At most a minute, no axes or grids, no toolbar |
| **Apps and Processes** | Every column you choose, with app icons | Name, ID, processor and memory, without icons |
| **GPU details** | *Details* and *Processes* tabs, from the card's tools | Not started: the GPU page's *Overview* tab |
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

**A device page (the Processor):**

| Full | Lightweight |
|---|---|
| ![The Processor, full](../screenshots/processor-light.png) | ![The Processor, Lightweight Mode](../screenshots/lightweight-processor-light.png) |

**A graphics card:** the full window's *Details* tab, and Lightweight
Mode's page without detailed statistics:

| Full | Lightweight |
|---|---|
| ![A GPU's Details, full](../screenshots/gpu-intel-details-light.png) | ![A GPU, Lightweight Mode](../screenshots/lightweight-gpu-light.png) |

**Preferences:** the notice at the top, and settings the mode fixes with
a padlock:

| Full | Lightweight |
|---|---|
| ![Preferences, System, full](../screenshots/preferences-system-light.png) | ![Preferences, System, Lightweight Mode](../screenshots/lightweight-preferences-light.png) |

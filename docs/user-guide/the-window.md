# The window: Overview, sidebar and toolbar

[User guide](../USER-GUIDE.md) › The window

Every picture here is shown in a light and a dark style, with the
*Okabe–Ito* palette, one of the five made for color blindness.

## The Overview

Proccoli always opens on the Overview: a live chart for every device, in
sections: *System* (processor, memory and battery), *Graphics*, *Storage*
and *Network*. With two or more drives or connections, the section's
header shows their total read and write speeds, or download and upload.
Each card adds the processor's temperature, or a graphics card's
temperature and memory (used / total). Click a card to open its page.

| Light | Dark |
|---|---|
| ![The Overview (light)](../screenshots/overview-light.png) | ![The Overview (dark)](../screenshots/overview-dark.png) |

Below the charts are the ten busiest apps and processes; click one to
open it in *Apps* or *Processes*. Sections with only a card or two sit
side by side when there's room, and the charts form a grid that fills as
much of the window as it can without any chart becoming taller than it is
wide. When they'd get too small, the busiest apps and processes move
below them, a scroll away.

| Light | Dark |
|---|---|
| ![The busiest apps and processes (light)](../screenshots/overview-busiest-light.png) | ![The busiest apps and processes (dark)](../screenshots/overview-busiest-dark.png) |

## The sidebar

Each part of your computer has its own entry in the sidebar, with a small
live chart. Overview, Apps and Processes always stay at the top.

- **The main menu:** the Proccoli logo in the top-left corner. Click it
  (or press F10) for *About Proccoli*, *Go To*, the sidebar's look,
  *Show Toolbar*, *Show All Details…*, *Export Statistics…*,
  *Preferences* and *Keyboard Shortcuts*.
- **Its look:** the logo → *Sidebar*: *Full*, *Icons Only* (a slim strip
  of icons; hover over one to see its name and usage) or *Hidden*. F9
  hides it and shows it again as it was. Proccoli remembers your choice.
  Without the sidebar, switch pages from the logo → *Go To*.

  | Light | Dark |
  |---|---|
  | ![The icons-only sidebar (light)](../screenshots/sidebar-icons-light.png) | ![The icons-only sidebar (dark)](../screenshots/sidebar-icons-dark.png) |

- **Each entry:** right-click it (or press the Menu key) to move it,
  minimize it to its name, or choose what it shows: name, description,
  usage and chart. Drag entries, or use Alt+Up and Alt+Down.
- **Graph Type:** each entry's chart is a small graph (the default) or a
  slim progress bar (Preferences → *Sidebar*), for every entry or for
  each one on its own.

  | Light | Dark |
  |---|---|
  | ![The sidebar with progress bars (light)](../screenshots/sidebar-progress-bars-light.png) | ![The sidebar with progress bars (dark)](../screenshots/sidebar-progress-bars-dark.png) |

- **Going back and forward:** through the pages you've visited with your
  mouse's back and forward buttons, or Alt+Left and Alt+Right.
- **Clicking:** the pointer turns into a hand over anything that opens
  something when clicked: the Overview's and a group's cards, the busiest
  apps and processes, the sidebar's entries, a chart's legend, *Detailed
  Statistics*.

### Groups

GPUs, Drives, Network and Batteries each get a group entry, with their
devices indented beneath it, once there are two of that kind. The group's
page shows a card per device side by side ([Devices](devices.md#groups)).
A single GPU or drive is an entry of its own; plug in a second one and
both move under a new group. To group a single device too, so nothing
moves, turn on *Group a Single Device* in Preferences → *Sidebar* →
*Groups*.

Click the arrow on a group to hide or show its devices; Proccoli
remembers. A group with its devices hidden shows each device's own
chart, in its color and with its name above it, drawn the way *Graph
Type* says: a small graph each, or a slim bar each (a bar only for
devices with a usage percentage, so not network connections).
Right-click a group (or open it in Preferences → *Sidebar*) to turn these
or the names off; *Show Devices on Collapsed Groups* turns them off for
every group. With them off, a collapsed group's graph has a line for
each of its devices.

| Light | Dark |
|---|---|
| ![Collapsed groups, a chart per device (light)](../screenshots/sidebar-group-collapsed-light.png) | ![Collapsed groups, a chart per device (dark)](../screenshots/sidebar-group-collapsed-dark.png) |

A device moves only within its group; a group moves with its devices.
To list a kind's devices on their own instead, turn its switch off in
Preferences → *Sidebar* → *Groups*: the group's entry and page go, and
its devices stay where the group was. Turn it on again to gather them
back, hidden or shown as you left them.

## The toolbar

Under each page's title, buttons for what you change most while looking
at charts: *Time Range* (its *Custom…* sets any range from 10 seconds to
30 days), *Graph Axes* and *Graph Grid*. Each has its name above it; the
menus show their current choice, and the switches slide right and take
the accent color when on. On the Processor page, a *Logical CPUs* switch
is always at the end.

| Light | Dark |
|---|---|
| ![The toolbar, with grids on (light)](../screenshots/toolbar-light.png) | ![The toolbar, with grids on (dark)](../screenshots/toolbar-dark.png) |

The toolbar shows only on pages with charts, and every switch applies to
every chart: *Graph Grid* draws grid lines on the page's charts, the
Overview's cards and the sidebar's charts alike. The ⋮ menu at its right
end (or a right-click on it) removes or adds back *Time Range*, *Graph
Axes* and *Graph Grid*. Drag one to move it, or focus it and press
Ctrl+Shift+Left or Right. *Reset Toolbar* puts it back as it was.
Changes show in Preferences too, and the other way round. To give the
charts the room, turn it off: the logo → *Show Toolbar*; the Processor
page then shows its own *Show Usages of Logical CPUs* switch instead.

## Narrow and portrait windows

On a narrow window the sidebar shows only its icons, still beside the
page (hover over one for its name and usage); widen the window and the
full sidebar is back. On a very narrow window (under about 400 pixels)
it folds away: open it from the logo → *Sidebar* → *Show the Sidebar*
(or F9), and it opens over the page. The menu always marks the mode you
chose, whatever the window's width.

| Light | Dark |
|---|---|
| ![A narrow window with the sidebar open (light)](../screenshots/narrow-sidebar-open-light.png) | ![A narrow window with the sidebar open (dark)](../screenshots/narrow-sidebar-open-dark.png) |

Charts rearrange to fit tall screens: pairs of charts stack, and the
Overview's cards go one per row. The charts on a page are all the same
height and grow or shrink together with the window.

| Light | Dark |
|---|---|
| ![A portrait window (light)](../screenshots/portrait-light.png) | ![A portrait window (dark)](../screenshots/portrait-dark.png) |

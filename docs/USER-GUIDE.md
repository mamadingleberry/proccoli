# Proccoli user guide

Everything Proccoli shows and does, every preference, the files it keeps,
and what to do when something goes wrong. The [README](../README.md) is
the short version.

## What it shows

Each part of your computer has its own entry in the sidebar, with a small
live chart. When you have two or more GPUs, drives, network connections
or batteries, they sit beneath a group entry for their kind (*GPUs*,
*Drives*, *Network*, *Batteries*), whose page compares them:

| Entry | What you'll find |
|---|---|
| **Overview** | A live chart for every device at a glance, in sections: *System* (processor, memory and battery), *Graphics*, *Storage* and *Network*, with the total read and write speeds, or download and upload, of two or more drives or connections in the section's header. Each card adds the processor's temperature or a graphics card's temperature and memory (used / total). Below, the ten busiest apps and processes. Click a chart or row to open its page. Proccoli always opens here. |
| **Apps** | The apps you're running, with the processor, memory, drive and graphics use of all their processes combined |
| **Processes** | Every process on the system, with columns you can choose |
| **Processor** | Total usage, or one chart with a line per core and a legend in the same space (in the legend, click a core to hide or show its line, or right-click it to show only that core, and right-click again for all; deselecting the last core shown brings them all back; in a small window, hover over a core for its usage); speed, temperature and processor details |
| **Memory** | Memory and swap usage, and the memory modules' type and speed (e.g. "16.0 GB DDR4 @ 2667 MT/s") |
| **GPU** (one per graphics card) | Usage, video engines, video memory, speed, power and temperature. On Intel graphics, *Details* and *Processes* tabs add per-engine statistics and per-app graphics use. On NVIDIA graphics, a *Details* tab adds utilisation, video engines, memory, clocks, temperature, power and fan from NVIDIA's own tools. On AMD graphics, a *Details* tab adds utilisation, engines, memory, clocks, temperatures, power, voltages and fan, with nothing extra to install. |
| **Drives** (one per drive) | How busy the drive is, read and write speeds, and totals |
| **Network** (one per connection) | Download and upload speeds, and totals. Charts are scaled to the connection's speed (Wi-Fi: its current rate), so the same traffic always looks the same |
| **Battery** (if you have one) | Charge, power draw and battery health |

Every page groups its charts into sections, such as *Activity*,
*Transfer* and *Properties* on a drive's page, or *Activity*, *Memory*,
*Clocks and Power* and *Cooling* on a graphics card's *Details* tab.

Drives and network connections come and go as you plug them in or
remove them. If Proccoli can't read a device, its entry stays in the
sidebar and its page says what went wrong, with *Try Again*.

## How it fits together

Proccoli is two programs, in two packages:

- **`proccoli`, the recorder** (package `proccoli`): reads your devices a
  few times a second, keeps the history, and sends the readings to any
  window that's open. It has no window of its own and needs no screen.
  It runs in the background while you're logged in (or from boot, if you
  choose), started by itself.
- **`proccoli-gui`, the window** (package `proccoli-gui`): shows what the
  recorder reads, the history, and the apps and processes. It starts the
  recorder if it isn't running.

```mermaid
flowchart LR
    subgraph computer["Your computer"]
        HW["Devices<br/>processor, memory, drives,<br/>network, graphics, battery"]
        subgraph rec["proccoli (background)"]
            R["the recorder"]
        end
        H[("history.sqlite3<br/>~/.local/state/proccoli")]
        W["proccoli-gui<br/>the window"]
        T["proccoli --watch<br/>a terminal, or over SSH"]
        A["the administrator helper<br/>only when you say yes"]
        E["Export Statistics<br/>CSV files in a folder you pick"]
    end
    HW -- "read" --> R
    R -- "writes" --> H
    R -- "live readings" --> W
    R -- "live readings" --> T
    H -- "earlier readings" --> W
    W -. "password asked first" .-> A
    W --> E
```

Nothing in it leaves your computer. On a server, install only the
`proccoli` package and use `proccoli --watch`. To record for every user
of a machine, one recorder can record for the whole machine instead
(*Recording for the whole machine*, below).

## Requirements

- **A recent Linux desktop:** Ubuntu 24.04 or newer, or Debian 13 or
  newer. Proccoli needs GTK 4.10 and libadwaita 1.5 or newer. It works on
  Wayland and on X11.
- **Python 3.10 or newer** with GTK bindings, all from the system's
  package manager:
  ```sh
  sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1
  ```
  The background recorder alone (`proccoli`, below) needs only
  `python3-gi`: no GTK, no desktop.
- **Optional:**
  - `intel-gpu-tools`: the detailed statistics for Intel graphics (AMD
    graphics need nothing extra)
  - NVIDIA's driver with `nvidia-settings` and/or `nvidia-smi` (from the
    driver's `nvidia-utils` package): the detailed statistics for NVIDIA
    graphics
  - `pkexec` (package `pkexec` or `policykit-1`): actions that need
    administrator rights
  - `dmidecode`: memory module details on systems that don't report them
    otherwise
  - NetworkManager: Wi-Fi network names

## Installing

Proccoli comes in two parts:

- **`proccoli-gui`:** the window.
- **`proccoli`:** the history and its background recorder. It
  needs no graphical libraries, so it can go on its own onto a server or
  any machine without a screen.

Installing `proccoli-gui` brings `proccoli` with it. Building the
packages needs `dpkg-deb` (on every Debian and Ubuntu system).

### The whole app

From the project folder:

```sh
packaging/build-deb.sh
sudo apt install ./dist/proccoli_1.0.0_all.deb ./dist/proccoli-gui_1.0.0_all.deb
```

Proccoli then appears in your app grid; from a terminal, the window is
`proccoli-gui`. The build also writes `dist/proccoli_1.0.0_SHA256SUMS`.
Packages downloaded from the
[release page](https://github.com/mamadingleberry/proccoli/releases) come
with it too: check them with `sha256sum -c proccoli_1.0.0_SHA256SUMS`
before installing them, since installing runs their scripts as
administrator. Installing over an older Proccoli keeps your history and
settings. Before 0.5.0 the recorder was called `proccoli-metrics` and
the window `proccoli`; installing 0.5.0 removes the old
`proccoli-metrics` package and switches its recorder over to the new
name. `proccoli` starts recording at once for everyone logged in, and at
every log-in after that.

### Only the recorder

On a machine without a screen, install only `proccoli` (build the
packages there, or build them elsewhere and copy the file over):

```sh
sudo apt install ./dist/proccoli_1.0.0_all.deb
proccoli --start-at-boot                 # optional: record from boot
proccoli --status                        # is it recording?
```

Its history is the same file the window uses, so installing the window
later shows everything recorded so far.

### Updating

Build again and install both packages it names at the end. A build
that isn't a tagged release gets a version of its own, such as
`1.0.0+dev.20261129T0900.1a2b3c4`, so apt replaces both packages
without `--reinstall`:

```sh
packaging/build-deb.sh
# then the line it prints, for example:
sudo apt install ./dist/proccoli_1.0.0+dev.20261129T0900.1a2b3c4_all.deb \
     ./dist/proccoli-gui_1.0.0+dev.20261129T0900.1a2b3c4_all.deb
```

Always install both from the same build: the window won't start with an
older `proccoli` (it says so, and how to fix it).

Quit Proccoli first; a running recorder picks up the new version the next
time it starts (`systemctl --user restart proccoli`).

### Without a package

`sudo packaging/install.sh` installs into `/usr/local` (`PREFIX=/usr` for
`/usr`): both parts by default, or `--metrics` for the recorder alone
(add `--gui` later for the window, which needs the recorder's part).

### From the folder, without installing

```sh
PYTHONPATH=src python3 -m proccoli            # the window (proccoli-gui)
PYTHONPATH=src python3 -m proccoli.metrics    # the recorder (proccoli), in the foreground (Ctrl+C stops it)
```

To look around without your own data, `--demo` shows made-up devices
and activity.

## Using Proccoli

- **Sidebar:**
  - The Proccoli logo in the top-left corner is the main menu: click it
    (or press F10) for *About Proccoli*, *Go To*, the sidebar's look,
    *Preferences* and more.
  - Choose how the sidebar looks from the logo → *Sidebar*: *Full*, *Icons
    Only* (a slim strip of icons; hover over one to see its name and
    usage) or *Hidden*. F9 hides it and shows it again as it was.
    Proccoli remembers your choice.
  - Without the sidebar, switch panes from the main menu: the logo →
    *Go To*.
  - Go back and forward through the panes you've visited with your mouse's
    back and forward buttons, or Alt+Left and Alt+Right.
  - Right-click an entry (or press the Menu key) to move it, minimise it
    to its name, or choose what it shows: name, description, usage and
    chart. You can also drag entries, or use Alt+Up and Alt+Down.
  - Overview, Apps and Processes always stay at the top.
  - **Groups:** GPUs, Drives, Network and Batteries each have a group
    entry with their devices indented beneath it, once there are two of
    that kind. A single GPU or drive is an entry of its own; plug in a
    second one and both move under a new group. To group a single device
    too, so nothing moves, turn on *Group a Single Device* in
    Preferences → Sidebar → *Groups*. The group's page shows
    a card per device side by side; Network and Drives also show their
    total (download and upload, reads and writes) on the group's entry.
    Click the arrow on a group to hide or show its devices; Proccoli
    remembers. A group with its devices hidden shows each device's own
    chart, in its color and with its name above it, drawn the way
    *Graph Type* says: a small graph each, or a slim bar each (a bar only
    for devices with a usage percentage, so not network connections).
    Right-click a group (or open it in Preferences → Sidebar) to turn
    these or the names off; *Show Devices on Collapsed Groups* turns them
    off for every group. With them off, a collapsed group's graph has a
    line for each of its devices.

    ![A collapsed GPUs group with a chart per GPU](screenshots/sidebar-group-collapsed.png)
    A device moves only within its group; a group moves with its devices.
    To list a kind's devices on their own instead, turn its switch off in
    Preferences → Sidebar → *Groups*: the group's entry and page go, and
    its devices stay where the group was. Turn it on again to gather them
    back, hidden or shown as you left them.
- **Apps and Processes:**
  - Right-click a row for *Information*, *End*, *Kill*, *Halt* and
    *Continue*. Processes also has *Options*, for priority and which
    processor cores the process may use.
  - Click a column header to sort by it, and type Ctrl+F to search.
- **Clicking:** the pointer turns into a hand over anything that opens
  something when clicked: the Overview's and a group's cards, the busiest
  apps and processes, the sidebar's entries, a chart's legend, *Detailed
  Statistics*.
- **Charts:** hover over a chart on a page or the Overview to see each
  line's value at that moment, and how long ago it was. With *Show Graph
  Axes* on, every chart has a value scale on its left: percentages, and
  speeds, clocks, power and temperatures in your *Data Unit Prefix*,
  network bits and *Temperature Unit*. Charts start
  full: when Proccoli starts, or you change the *Graph Time Range* or
  *Update Interval*, they show the readings it kept before, redrawn for
  the new range, and so do the GPU *Details* charts. Any part of a chart
  with nothing to show (before the readings start, while Proccoli wasn't
  running, or where a reading is missing) is marked with gray diagonal
  stripes; hover over it to see when that was ("No Data (from 30 - 15
  seconds ago)"). Preferences → Appearance → *No Data* chooses how:
  *Striped* (the default), *Labelled* (a dotted bar with that text on it
  where there's room) or *Hidden* (not marked). Ranges of 30 minutes or more show each
  point as the average of several readings, so a day takes no more
  memory than ten minutes, and 30 days no more than a day; a short spike
  looks smaller there than at a shorter range. Beyond a day, charts are
  drawn from each minute's average in the history, so 30 days is the
  longest range. Without *Keep History*, a chart only shows this run, and
  at a long range each point appears once its readings are in (at 30
  days, every 36 minutes).
- **Toolbar:** under each page's title, buttons for what you change
  most while looking at charts: *Time Range* (its *Custom…* sets any
  range from 10 seconds to 30 days), *Graph Axes* and *Graph Grid*. Each has its name above it; the menus show their
  current choice, and the switches slide right and take the accent
  color when on. On the Processor page, a *Logical CPUs* switch is
  always at the end. The toolbar shows only on pages with charts, and
  every switch applies to every chart: *Graph Grid* draws grid lines on
  the page's charts, the Overview cards and the sidebar's charts alike.
  The ⋮ menu at its right end (or a right-click on it) removes or adds
  back *Time Range*, *Graph Axes* and *Graph Grid*. Drag one to move it, or focus it and press Ctrl+Shift+Left or Right. *Reset
  Toolbar* puts it back as it was. Changes show in Preferences too, and
  the other way round. To give the charts the room, turn it off: the
  logo → *Show Toolbar*; the Processor page then shows its own *Show
  Usages of Logical CPUs* switch instead.
- **How Proccoli reads and records:** a small helper, `proccoli`,
  takes every reading and keeps the history, from when you log in,
  window or not; the window shows what it sends and reads nothing itself.
  It's on for everyone once installed, and opening Proccoli starts it if
  it isn't running. *Start at Boot* (Preferences → *Recording*)
  also has it record before you log in and after you log out; the
  first time Proccoli opens with it off, it asks once whether to turn it
  on (for your account only). If the
  window stops getting readings, a banner above the pages says so, with
  *Try Again*. It has no window, so it never asks for a password itself:
  for Intel GPU *Details*, which need one, Proccoli's window asks when
  you click *Authenticate* on the GPU page (or at start-up), starts
  `intel_gpu_top` and hands it to the recorder, which records its
  readings from then on, even after the window closes, until you log
  out or change its update interval. It uses about 35 MiB of memory and
  around 1 % of one processor core. On the *Apps* page it counts as part
  of Proccoli; on *Processes* it's `proccoli`. *Recording* in
  Preferences says since when. From a terminal: `proccoli
  --status` says the same (and whether it records from boot), `proccoli
  --watch` shows the readings, processes and logs in the terminal (see
  [In a terminal](#in-a-terminal)), and `proccoli
  --start-at-boot` or `--no-start-at-boot` turns recording from boot on
  or off.
- **Exporting statistics:** the logo → *Export Statistics…* (or
  Preferences → *Recording* → *Export…*) asks *What to Export*: *This
  Session* (since Proccoli started; the default), the *Last Hour*, *Last
  Day* or *Last Week*, or *All Saved History*. It shows about how big
  that will be before you pick a folder, and says so if the folder's disk
  hasn't room. Proccoli makes a new folder there
  (`proccoli-statistics-20261124T101530Z`), so nothing is overwritten;
  the toast shows its progress, and *Cancel* stops it and removes the
  folder. It holds a CSV file per device, which opens in any
  spreadsheet: the first column is the time in UTC (for example
  `2026-11-24T05:05:15.244Z`) and the others name the reading and its
  unit (`usage_percent`, `temperature_celsius`, `read_bytes_per_second`,
  `used_bytes`). Proccoli keeps every reading for a day (by default),
  then minutes for 30 days, then hours: older parts of the range are in
  `…-minutes.csv` and `…-hours.csv` files with each minute's or hour's
  average, minimum and maximum, and no time is in two files. With *All
  Saved History* you can also turn on *Include the History Database*
  for a copy of the database file itself (`history.sqlite3`), to query
  with your own tools.

  ![Export Statistics: what to export, and about how big it is](screenshots/dialog-export.png)
  `export.json` lists the range, the times Proccoli was running in it
  (gaps between them are times it wasn't), the files, devices and
  units. It also says what
  each device is (its description and the details its page lists under
  *Properties*, such as the model, driver or capacity, and anything that
  changed while it was recorded) and which computer, operating system,
  kernel and Proccoli version the readings came from. `devices.csv` has
  the same device details for a spreadsheet, one row per detail. The
  computer's name is never included, and neither are network cards'
  hardware addresses unless you turn on Preferences → *Recording* →
  *Include Hardware Addresses*.
- **An Intel GPU nothing is using** shows 0 % and its speed as *Idle*,
  without a password (laptops that draw the desktop on another GPU often
  leave the Intel one asleep). Until a program opens it, its usage comes
  from how long the GPU spends asleep, which reads a little high for
  light loads.
- **Graphics details:** on an Intel GPU, open the *Details* tab for
  per-engine charts, frequency, power, memory bandwidth and interrupts,
  and the *Processes* tab for each app's graphics use. In a chart's
  legend, click a line to hide or show it, or right-click it to show only
  that line (right-click again for all). ⋮ → *Update Interval* sets how
  often `intel_gpu_top` takes a reading. On an NVIDIA GPU, the *Details*
  tab shows what NVIDIA's tools report, laid out the same way; its first
  line says which tool is in use. On an AMD GPU, the *Details* tab reads
  the driver's own statistics, so it needs no tool and no password. On a
  processor with built-in AMD graphics it also shows the processor's
  side: the package's power split into the cores and the rest of the
  chip, the hottest core's temperature, and what's holding the speed back
  (a power or temperature limit) under *Power*. Its *Engines* chart counts
  only the apps Proccoli can see (yours, or every app after *Show All
  Details*). On all three, the charts fill the window in
  columns, start in the GPU's sidebar color, show their readings in your
  units, and follow every chart preference (axes, grids, *Graph Time
  Range*) as soon as you change it. A chart with one line has no legend;
  its value is under its title. The GPU page's *Detailed Statistics* property says
  what Proccoli found for that card, or why there's nothing more.

  ![An AMD GPU's Details tab](screenshots/demo-amd-details.png)
- **Built-in AMD graphics:** such a GPU uses the computer's own memory.
  The *Overview* tab shows it as *Graphics Memory*: the part set aside
  for graphics plus the shared memory the GPU is using, and the *Video
  Memory* columns of Apps and Processes count both too. The power
  reading there is the whole processor's (*Processor Package Power*),
  because that's what the chip reports.
- **Narrow and portrait windows:** on a narrow window the sidebar shows
  only its icons, still beside the page (hover over one for its name and
  usage); widen the window and the full sidebar is back. On a very narrow
  window (under about 400 pixels) it folds away: open it from the logo →
  *Sidebar* → *Show the Sidebar* (or F9). The menu always marks the mode
  you chose, whatever the window's width. Charts rearrange to fit tall
  screens. The charts on a page are all the same
  height and grow or shrink together with the window.
  On the Overview, the charts form a grid that fills as much of the
  window as it can without any chart becoming taller than it is wide.
  Sections with only a card or two sit side by side when there's room.
  When they'd get too small, the busiest apps and processes move
  below them, a scroll away.

### In a terminal

`proccoli --watch` shows Proccoli in the terminal, over SSH too and on a
computer without a screen. It comes with the recorder, so it works
where only `proccoli` is installed. It has three tabs:

![proccoli --watch: each device with a bar and its readings](screenshots/watch-overview.png)

- **Overview:** each device with its readings, as the sidebar shows
  them, and a bar: a thin line from 0 to the reading between two marks
  (`│━━━━━━        │  37 %`). A network connection has its two speeds and no bar. If the
  recorder isn't running, it says so and how to start it (`systemctl
  --user start proccoli`), and fills in as soon as it starts.
- **Processes:** every process with its processor and memory use, PID
  and user (and GPU use, where the recorder reads it). You can sort it
  and filter it by name; to end a process, use the window. It reads the
  processes only while this tab is showing.

  ![proccoli --watch, the Processes tab](screenshots/watch-processes.png)
- **Logs:** what the recorder and the window log
  (`~/.local/state/proccoli/proccoli.log` and `proccoli-gui.log`), from
  the moment `--watch` started. Each line says which program wrote it.
  On systems with systemd, it also shows systemd's own lines about the
  recorder, starting with its last 10: when it started, stopped or
  failed, and how much memory it used. These explain a recorder that
  went missing. Only the last 1000 lines are kept; `--log-lines N` keeps another
  number (10 to 100 000).

| Keys | Action |
|---|---|
| Tab / Shift+Tab, or 1, 2, 3 | Next or previous tab, or a tab by number |
| ↑ ↓, Page Up / Page Down, Home / End | Scroll |
| s / S | Processes: sort by the next column / reverse the order |
| / then Enter | Processes: filter by name (Esc clears it) |
| f | Logs: pause or follow new lines (scrolling up pauses; End follows) |
| q or Ctrl+C | Quit |

When the output goes to a pipe or a file, or with `--plain`, it prints a
line per update instead, the way older versions did. It uses no colors,
so it looks the same in any terminal, and it's light enough for a small
computer such as a Raspberry Pi: about 30 MB of memory.

### Command line

Both programs list their options with `--help`, and have a man page
(`man proccoli`, `man proccoli-gui`).

**`proccoli`**, the recorder. Without options it records in the
foreground until stopped (usually systemd runs it for you):

| Option | What it does |
|---|---|
| `--watch` | The readings, processes and logs in the terminal (above) |
| `--plain` | With `--watch`: a line per update instead |
| `--log-lines N` | With `--watch`: keep the last N log lines (1000 by default) |
| `--status` | Who's recording, since when, and how big the history is |
| `--once` | Read every device once, print it, and write nothing: a quick check that Proccoli can read your hardware |
| `--start-at-boot` | Record from boot, not only while you're logged in |
| `--no-start-at-boot` | Record only while you're logged in (the default) |
| `--system` | Record for the whole machine; the system service runs this (see *Recording for the whole machine*) |
| `--debug` | Write debugging detail to the terminal |
| `--version` | Its version |

**`proccoli-gui`**, the window:

| Option | What it does |
|---|---|
| `--demo` | Made-up devices and activity instead of your own |
| `--lightweight` | Lightweight Mode for this run (see *Lightweight mode*) |
| `--debug` | Write debugging detail to the terminal |
| `--version` | Its version |

### Keyboard shortcuts

| Keys | Action |
|---|---|
| F9 | Show or hide the sidebar |
| F10 | Open the main menu |
| Alt+Left / Alt+Right | Back / forward to the panes you visited |
| Alt+Up / Alt+Down | Move the selected sidebar entry |
| Ctrl+Shift+Left / Right | Move the focused toolbar button |
| F2 (or Ctrl+,) | Preferences |
| F1 (or Ctrl+?) | Keyboard shortcuts |
| Ctrl+Q | Quit |
| Ctrl+F | Search Apps or Processes |
| Ctrl+I | Information about the selected app or process |
| Delete | End the selected app or process |
| Ctrl+Delete | Kill the selected app or process |

## Administrator rights

Proccoli can show and do most things without a password. A few things
need administrator rights:
- detailed Intel graphics statistics, on most systems;
- ending, halting or changing the priority of other users' processes;
- drive activity of other users' processes;
- memory module details, on systems that don't report them otherwise.

At start-up Proccoli offers to unlock these, and you can say *Not Now*.
Each page also keeps its own button, and the main menu has *Show All
Details…*. To stop the offer at start-up, turn off Preferences → System
→ *Ask for Administrator Rights at Start-Up*.

When you agree, your system asks for your password, and Proccoli runs a
small helper as administrator. The helper does only these specific jobs
and checks everything it's asked to do. Reading memory module and Intel
graphics details keeps your password for a few minutes; ending, halting
or changing another user's process, and showing other users' drive
activity, ask for it every time. These features need Proccoli to
be **installed**: a copy run straight from the project folder leaves them
off, because its files can be changed without administrator rights.

## Graphics support

What each kind of graphics card shows, and what it needs:

| Graphics | Usage, speed, memory on its page | *Details* and *Processes* tabs | Needs |
|---|---|---|---|
| **Intel** | Yes, without a password | Engines, frequency, power, memory bandwidth, interrupts; each app's use | `intel-gpu-tools`; your password on most systems (kept for a few minutes) |
| **AMD** (`amdgpu` driver) | Yes | Engines, clocks, power, temperatures, memory; on processors with built-in graphics, the processor's side too | Nothing extra, no password |
| **AMD** (older `radeon` driver) | Yes | No *Details* tab | – |
| **NVIDIA** | Yes | What NVIDIA's tools report, laid out the same way | NVIDIA's driver with `nvidia-smi` (and on X11 `nvidia-settings`), no password |

## Preferences

![Preferences, Appearance](screenshots/dialog-preferences.png)

Open with F2 (or Ctrl+,) or from the main menu.

Six pages, chosen at the bottom; the search button finds any setting.

- **Appearance:**
  - *Style:* style and color palette. Styles: *Follow System*,
    *Light*, *Dark*; light tints (*Sand*, *Sky*, *Mint*, *Rose*,
    *Lavender*, *Paper*, *Solarized Light*, *Gruvbox Light*, *Catppuccin
    Latte*, *High Contrast Light*); dark tints (*Twilight*, *Midnight*,
    *Nord*, *Dracula*, *Gruvbox Dark*, *Solarized Dark*, *Catppuccin
    Mocha*, *Tokyo Night*, *Forest*, *Ember*, *Black*, *High Contrast
    Dark*). Palettes for the charts: *System* (your desktop's
    accent color first); five made to stay distinguishable with color
    blindness (*Okabe–Ito*, *Tol Bright*, *Tol Vibrant*, *Tol Muted*,
    *Viridis*); data-visualization sets (*Tableau 10*, *Matplotlib*,
    *ColorBrewer Set 1* and *Dark 2*); editor themes (*Catppuccin*,
    *Gruvbox*, *One*, *Tokyo Night*); and terminal schemes (*GNOME*,
    *Tango*, *Solarized*, *Linux Console*, *XTerm*, *Rxvt*, *Nord*).
  - *Graphs:* axes, grids, and *Graph Time Range* (how much time charts
    show, whatever the update interval: 30 seconds to a day, or
    *Custom…*, any number of seconds, minutes, hours or days from 10
    seconds to 30 days).
  - *Units:* data units, network speeds in bits, temperature unit.
- **Sidebar:** its *Style*: *Full*, *Icons Only* or *Hidden*, as in the
  main menu (no *Full* in Lightweight Mode); the *Graph Type* (an area
  chart or a progress bar), and for each entry what it shows, where it
  sits, and its own *Graph Type* if it should differ from the rest
  (*Default* follows the one for all entries).
- **Tables:** *Normalize Processor Usage* (on, each app's or process's
  processor use is its share of the whole processor, so the column adds
  up to the total; off, one fully busy core is 100 %, as in `top`), *Show
  Niceness Values*, and which columns *Apps* and *Processes* show (each
  list opens in place).
- **Recording:**
  - *History:* keep a history of every reading (on by default), how many
    hours every reading is kept, the most it may take on disk (512 MiB by
    default).
  - *In the Background:* *Start at Boot*, to record before you log in
    and after you log out too. While you're logged in, the recorder
    always runs; opening Proccoli starts it if it was stopped.
  - *Exports:* whether exports include network cards' hardware addresses
    (off by default).
  - *Status and Actions:* since when it's been recording, how much the
    history takes now with *Delete History…*, and *Export…*.
- **Devices:** whether to list virtual drives and network connections;
  detailed GPU statistics on or off per graphics card, and how often
  `intel_gpu_top` takes a reading (how much time their charts show is
  the *Graph Time Range*).
- **System:**
  - *Memory Use:* *Lightweight Mode* (see *Lightweight mode* below).
  - *Readings:* *Update Interval* (how often Proccoli takes readings:
    every 1, 2, 3, 5 or 10 seconds; 1 by default. It replaced *Refresh
    Speed*, whose fastest choices went too fast; a choice you made there
    carries over).
  - *Administrator Rights:* whether to offer them at start-up.
  - *Diagnostics:* the log's detail level and size, with a button to
    open its folder.

## Lightweight mode

For older machines, or to leave Proccoli running all day: Preferences →
System → *Memory Use* → *Lightweight Mode*, then *Restart Now* (or start
it once with `proccoli-gui --lightweight`). Proccoli then uses less than half
the memory and processor time of the full window:

![The Overview in Lightweight Mode](screenshots/lightweight-overview.png)

- pages are built when you open them, and let go a minute after you leave;
- the Overview lists every device's readings with a small chart of its
  recent use, and the five busiest apps and processes (without icons);
- each device page draws only its main chart; the others show their
  figures as text;
- the sidebar is *Icons Only* or *Hidden* (logo → *Sidebar*), so the
  charts are on the Overview, in one place;
- charts show at most a minute, without axes or grids, and there's no
  toolbar;
- Apps and Processes show name, ID, processor and memory, without icons;
- it draws without the graphics card's 3D driver (plain software drawing,
  which takes far less memory);
- the system style and colors are used, the log keeps only warnings,
  and GPU detailed statistics aren't started.

Your own choices for all of these are kept and come back when you turn
the mode off. Preferences says so at the top of each page that has some,
and shows them greyed out with a padlock (point at it for why); its
*Lightweight Mode* switch shows the mode Proccoli is running in; flip it
and *Restart Now* to change.

## Accessibility

- **Color blindness:** five chart palettes stay distinguishable with
  each kind of color blindness (*Okabe–Ito*, *Tol Bright*, *Tol
  Vibrant*, *Tol Muted*, *Viridis*; Preferences → *Appearance*). Color is
  never the only sign: every line has its name in the legend and the
  hover box, every bar its percentage, and times with no data are
  shaded with stripes.
- **Contrast:** the *High Contrast Light* and *High Contrast Dark*
  styles (Preferences → *Appearance*).
- **Keyboard:** every page, menu and dialog works from the keyboard;
  the shortcuts are listed above, and in the app with Ctrl+?.
- **Screen readers:** charts, bars and buttons have names a screen
  reader reads, and each sidebar entry says its current reading.
- **Text size:** Proccoli's text, the charts' labels included, follows
  GNOME's *Large Text* setting.
- **The pointer** turns into a hand over everything that opens
  something when clicked.

## Files Proccoli keeps

- **Settings:** in your desktop's settings store (dconf), under
  `/io/github/mamadingleberry/Proccoli/`. To reset everything:
  `dconf reset -f /io/github/mamadingleberry/Proccoli/`
- **History:** `~/.local/state/proccoli/history.sqlite3`, readable only
  by you. Every reading Proccoli shows, with times in UTC: every reading
  for a day (*Keep Every Reading For*), then each minute's average,
  minimum and maximum for 30 days, then each hour's for as long as there's
  room. It also notes what each device is (its description and details)
  whenever that changes, so exports can say so. That's typically 40–50
  MiB after a year and about 120 MiB after
  ten; it never grows past *Maximum Size* (512 MiB by default), dropping
  the oldest hours first. Turn it off, change the limits, or delete it in
  Preferences → *Recording*. Older versions of Proccoli kept CSV
  files in `~/.local/state/proccoli/stats/`; they're moved into the
  history the first time this version starts, and the folder is removed.
- **Background recording:** `proccoli` keeps its own log beside
  the window's, `~/.local/state/proccoli/proccoli.log`, with the
  same level and size limit, and `history.lock` there says which of the
  two is writing the history. Its systemd user unit is
  `proccoli.service` (`journalctl --user -u proccoli`
  shows its messages too). One recorder per user is enough: started
  again while one runs, `proccoli` says which process records and exits.
  If it stops for any reason other than `systemctl --user stop
  proccoli`, systemd starts it again within 10 seconds.
- **Diagnostics log:** the window's is
  `~/.local/state/proccoli/proccoli-gui.log` (`proccoli.log` before
  0.5.0, which is now the recorder's), readable
  only by you. By default it records everything (*Everything (Debug)*),
  with times in UTC (for example `2026-11-23T21:41:25.154Z`). It's capped
  at 1 MiB by default, plus one older file. Set the level or size, or turn
  it off, in Preferences → System → *Diagnostics*.

## Privacy

- **Nothing leaves your computer.** Proccoli makes no network
  connections: no updates check, no statistics sent, no account.
- **What it records:** your devices' readings (usage, speeds,
  temperatures, power, memory) and what each device is (its model and
  details). Not which apps or processes ran, not window titles, not
  file names.
- **Where, and for how long:** in `history.sqlite3`, readable only by
  you, for as long as *Files Proccoli keeps* above says, never past its
  size limit; Preferences → *Recording* turns it off or deletes it.
  The machine recorder keeps its history in `/var/lib/proccoli/`,
  readable only by root and the `proccoli` group.
- **Logs** stay in `~/.local/state/proccoli/`, readable only by you.
- **Exports** never include your computer's name, and include network
  cards' hardware addresses only if you turn that on.
- **The About dialog's *Troubleshooting* text**, for a bug report, says
  which versions and graphics you have, never your name, your
  computer's name or your home folder.

## Recording for the whole machine

By default each person's own recorder keeps their own history while
they're logged in (or from boot, with *Start at Boot*). An administrator
can instead run one recorder for the whole machine, from boot, whoever
is logged in:

```sh
sudo systemctl enable --now proccoli-system.service
sudo adduser YOUR-NAME proccoli      # for each person who should see it; log in again
```

- **Who sees it:** members of the `proccoli` group. Their window shows
  the machine's recorder and its history, and fills the time before it
  started from their own history. Everyone else keeps their own recorder
  and history, as before.
- **Their own recorders stand down** while the machine's runs; their
  history stays on disk. If the machine's recorder is stopped, start
  your own again with `systemctl --user start proccoli` (or log in
  again).
- **Settings:** `/etc/proccoli/recorder.conf` sets how often it reads
  (`update-interval`: `1-second` to `10-seconds`), the history's largest
  size (`history-max-size`, MiB) and how long every reading is kept
  (`history-detail-hours`). Restart it after a change:
  `sudo systemctl restart proccoli-system.service`. In the window,
  Preferences shows these greyed out with a padlock.
- **Files:** the history is `/var/lib/proccoli/history.sqlite3`,
  readable by the `proccoli` group only, and its log
  `/var/lib/proccoli/proccoli.log` (`journalctl -u proccoli-system` shows
  its messages too). It runs as the `proccoli` user with no extra rights:
  it sees other people's processes only as any user does.
- **Detailed Intel statistics** from the machine's recorder need it to
  be started by root: a member's own password doesn't hand it them.
- **Turning it off:** `sudo systemctl disable --now proccoli-system.service`.
  Each person's recorder starts again at their next log-in.

## Troubleshooting

- **Reporting a problem:** the logo → *About Proccoli* → *Troubleshooting*
  has the versions of Proccoli and its libraries, your system and session,
  and which recorder the window follows, ready to copy or save into a
  report (*Report an Issue* opens the project's issues). It names nothing
  about you or your machine. *What's New* there lists this version's
  changes.

  ![About Proccoli's Details: what Proccoli does, with links to the user guide, the releases and the security policy](screenshots/dialog-about-details.png)
- **"Proccoli Needs Reinstalling" or "Proccoli Couldn't Start":** the
  window says what went wrong. *Needs Reinstalling* means `proccoli` and
  `proccoli-gui` are from different builds: install both from the same
  build (see *Updating*).
- **No Details tab on an Intel GPU:** install `intel-gpu-tools`.
- **No Details tab on an AMD GPU:** older AMD cards use the `radeon`
  driver, which doesn't publish these statistics; only cards using
  `amdgpu` get the tab. The GPU page's *Detailed Statistics* property
  says which applies.
- **NVIDIA details come from nvidia-smi, not nvidia-settings:**
  `nvidia-settings` can only read usage in an X11 session. In a Wayland
  session (Ubuntu's default) Proccoli uses `nvidia-smi` instead, and the
  *Details* tab says so. The open `nouveau` driver isn't supported by
  NVIDIA's tools.
- **A page says a device "isn't available":** Proccoli couldn't read it.
  The page says why; *Technical Details* has more (*Copy Details* copies
  it for a bug report), and *Try Again* tries once more.
- **"Show Detailed Statistics" or process actions do nothing:** make sure
  Proccoli is installed (not only run from the folder) and that `pkexec`
  is installed.
- **Something looks wrong or the window stops responding:** check the
  log (Preferences → System → *Diagnostics* → *Open Folder*). If the
  window ever stops responding for more than a few seconds, Proccoli
  writes details of where it was stuck there.

## Uninstalling

```sh
systemctl --user disable --now proccoli   # if you turned on background recording
sudo apt remove proccoli-gui proccoli   # if you installed the packages
sudo packaging/install.sh --uninstall  # if you used install.sh
```

To keep the recorder but remove the window: `sudo apt remove proccoli-gui`, or `sudo packaging/install.sh --gui --uninstall`.
Removing Proccoli never deletes your history or settings; *Files
Proccoli keeps* (above) says where they are.

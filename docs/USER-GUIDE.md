# Proccoli user guide

Everything Proccoli shows and does, every preference, the files it keeps,
and what to do when something goes wrong. The [README](../README.md) is
the short version.

> Proccoli was written with Claude (an AI assistant by Anthropic) in Claude Code, and is reviewed by its maintainer.

The pictures in this guide use the light style and a palette made for
color blindness; *Preferences* shows the dark style too. They show the demo
(`proccoli-gui --demo`): a made-up computer, so nothing in them is real.

![The Overview](screenshots/overview-light.png)

## What it shows

Each part of your computer has its own entry in the sidebar, with a small
live chart. When you have two or more GPUs, drives, network connections
or batteries, they sit beneath a group entry for their kind (*GPUs*,
*Drives*, *Network*, *Batteries*), whose page compares them:

| Entry | What you'll find |
|---|---|
| **[Overview](user-guide/the-window.md#the-overview)** | A live chart for every device at a glance, in sections, and the ten busiest apps and processes. Proccoli always opens here. |
| **[Apps](user-guide/apps-and-processes.md#apps)** | The apps you're running, with the processor, memory, drive and graphics use of all their processes combined |
| **[Processes](user-guide/apps-and-processes.md#processes)** | Every process on the system, with columns you can choose |
| **[Processor](user-guide/devices.md#processor)** | Total usage, or a line per core; speed, temperature and processor details |
| **[Memory](user-guide/devices.md#memory)** | Memory and swap usage, and the memory modules' type and speed |
| **[GPU](user-guide/devices.md#graphics-cards)** (one per graphics card) | Usage, video engines, video memory, speed, power and temperature; on Intel, AMD and NVIDIA, *Details* and *Processes* tabs with the card's own statistics |
| **[Drives](user-guide/devices.md#drives)** (one per drive) | How busy the drive is, read and write speeds, and totals |
| **[Network](user-guide/devices.md#network)** (one per connection) | Download and upload speeds, and totals |
| **[Bluetooth](user-guide/devices.md#bluetooth)** (if you have it) | What it sends and receives, each device's battery over time, whether it's on, and each connected device's kind, battery and sound format |
| **[Battery](user-guide/devices.md#battery)** (if you have one) | Charge, power draw and battery health |

## The guide

1. **[Getting started](user-guide/getting-started.md):** how Proccoli's
   two programs fit together, requirements, installing, updating and
   uninstalling.
2. **[The window](user-guide/the-window.md):** the Overview, the sidebar
   and its groups, the toolbar, narrow and portrait windows.
3. **[Devices](user-guide/devices.md):** each device's page, graphics
   support by vendor, groups, and administrator rights.
4. **[Apps and processes](user-guide/apps-and-processes.md):** sorting,
   searching, information, options, ending and pausing.
5. **[Charts, history and exporting](user-guide/charts-and-history.md):**
   reading charts, time ranges, No Data, how Proccoli records, and
   *Export Statistics*.
6. **[Preferences](user-guide/preferences.md):** every page.
7. **[Lightweight Mode](user-guide/lightweight-mode.md):** what changes,
   side by side with the full window.
8. **[In a terminal](user-guide/terminal.md):** `proccoli --watch` and
   every command-line option.
9. **[In a browser](user-guide/browser.md):** the browser view on this
   computer, *Open in Browser*, and what it shows.
10. **[Accessibility](user-guide/accessibility.md):** color-blind palettes,
   high contrast, keyboard shortcuts, screen readers.
11. **[Files and privacy](user-guide/files-and-privacy.md):** what
    Proccoli keeps and where, what it never records, and recording for
    the whole machine.
12. **[Troubleshooting](user-guide/troubleshooting.md):** reporting a
    problem, and common ones.

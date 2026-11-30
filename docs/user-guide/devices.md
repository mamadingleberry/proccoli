# Devices: processor, memory, drives, network, battery and graphics

[User guide](../USER-GUIDE.md) › Devices

Each device has a page, opened from its sidebar entry or its card on the
Overview. Every page groups its charts into titled sections, such as
*Activity*, *Transfer* and *Properties* on a drive's page, or
*Activity*, *Memory*, *Clocks and Power* and *Cooling* on a graphics
card's *Details* tab. *Properties* at the end of each page lists what the
device is: its model, driver, capacity and so on.

Drives and network connections come and go as you plug them in or remove
them. If Proccoli can't read a device, its entry stays in the sidebar and
its page says what went wrong, with *Try Again*.

## Processor

Total usage, speed and temperature, and the processor's details.

| Light | Dark |
|---|---|
| ![The Processor page (light)](../screenshots/processor-light.png) | ![The Processor page (dark)](../screenshots/processor-dark.png) |

Turn on *Logical CPUs* (in the toolbar) for one chart with a line per
core and a legend in the same space. In the legend, click a core to hide
or show its line, or right-click it to show only that core, and
right-click again for all; deselecting the last core shown brings them
all back. In a small window, hover over a core for its usage.

| Light | Dark |
|---|---|
| ![Each core's usage (light)](../screenshots/processor-each-core-light.png) | ![Each core's usage (dark)](../screenshots/processor-each-core-dark.png) |

## Memory

Memory and swap usage, and the memory modules' type and speed (for
example "16.0 GB DDR4 @ 2667 MT/s"; on some systems that needs
[administrator rights](#administrator-rights)).

| Light | Dark |
|---|---|
| ![The Memory page (light)](../screenshots/memory-light.png) | ![The Memory page (dark)](../screenshots/memory-dark.png) |

## Drives

How busy the drive is, its read and write speeds, and totals.

| Light | Dark |
|---|---|
| ![A drive's page (light)](../screenshots/drive-light.png) | ![A drive's page (dark)](../screenshots/drive-dark.png) |

## Network

Download and upload speeds, and totals. Charts are scaled to the
connection's speed (Wi-Fi: its current rate), so the same traffic always
looks the same. With NetworkManager, a Wi-Fi connection shows its
network's name.

| Light | Dark |
|---|---|
| ![A Wi-Fi connection's page (light)](../screenshots/network-light.png) | ![A Wi-Fi connection's page (dark)](../screenshots/network-dark.png) |

## Battery

Charge, power draw and the battery's health (its capacity now against
when new), if the computer has a battery.

| Light | Dark |
|---|---|
| ![The Battery page (light)](../screenshots/battery-light.png) | ![The Battery page (dark)](../screenshots/battery-dark.png) |

## Graphics cards

Each graphics card's page has its usage, video engines, video memory,
speed, power and temperature on its *Overview* tab.

| Light | Dark |
|---|---|
| ![A GPU's Overview tab (light)](../screenshots/gpu-light.png) | ![A GPU's Overview tab (dark)](../screenshots/gpu-dark.png) |

**Details:** on Intel, AMD and NVIDIA graphics, a *Details* tab adds the
card's own statistics. On an Intel GPU: per-engine charts, frequency,
power, memory bandwidth and interrupts. ⋮ → *Update Interval* sets how
often `intel_gpu_top` takes a reading.

| Light | Dark |
|---|---|
| ![An Intel GPU's Details tab (light)](../screenshots/gpu-intel-details-light.png) | ![An Intel GPU's Details tab (dark)](../screenshots/gpu-intel-details-dark.png) |

On an AMD GPU, the *Details* tab reads the driver's own statistics, so it
needs no tool and no password: engines, memory, clocks, temperatures,
power, voltages and fan. On a processor with built-in AMD graphics it
also shows the processor's side: the package's power split into the
cores and the rest of the chip, the hottest core's temperature, and
what's holding the speed back (a power or temperature limit) under
*Power*. Its *Engines* chart counts only the apps Proccoli can see
(yours, or every app after *Show All Details*).

| Light | Dark |
|---|---|
| ![An AMD GPU's Details tab (light)](../screenshots/gpu-amd-details-light.png) | ![An AMD GPU's Details tab (dark)](../screenshots/gpu-amd-details-dark.png) |

On an NVIDIA GPU, the *Details* tab shows what NVIDIA's tools report
(utilization, video engines, memory, clocks, temperature, power and fan),
laid out the same way; its first line says which tool is in use.

On all three, the charts fill the window in columns, start in the GPU's
sidebar color, show their readings in your units, and follow every chart
preference (axes, grids, *Graph Time Range*) as soon as you change it. In
a chart's legend, click a line to hide or show it, or right-click it to
show only that line (right-click again for all). A chart with one line
has no legend; its value is under its title. The GPU page's *Detailed
Statistics* property says what Proccoli found for that card, or why
there's nothing more; Preferences → *Devices* turns the detailed
statistics off for a card.

**Processes:** the *Processes* tab lists each app's graphics use on that
card.

| Light | Dark |
|---|---|
| ![A GPU's Processes tab (light)](../screenshots/gpu-processes-light.png) | ![A GPU's Processes tab (dark)](../screenshots/gpu-processes-dark.png) |

**An Intel GPU nothing is using** shows 0 % and its speed as *Idle*,
without a password (laptops that draw the desktop on another GPU often
leave the Intel one asleep). Until a program opens it, its usage comes
from how long the GPU spends asleep, which reads a little high for light
loads.

**Built-in AMD graphics** use the computer's own memory. The *Overview*
tab shows it as *Graphics Memory*: the part set aside for graphics plus
the shared memory the GPU is using, and the *Video Memory* columns of
Apps and Processes count both too. The power reading there is the whole
processor's (*Processor Package Power*), because that's what the chip
reports.

### Graphics support

What each kind of graphics card shows, and what it needs:

| Graphics | Usage, speed, memory on its page | *Details* and *Processes* tabs | Needs |
|---|---|---|---|
| **Intel** | Yes, without a password | Engines, frequency, power, memory bandwidth, interrupts; each app's use | `intel-gpu-tools`; your password on most systems (kept for a few minutes) |
| **AMD** (`amdgpu` driver) | Yes | Engines, clocks, power, temperatures, memory; on processors with built-in graphics, the processor's side too | Nothing extra, no password |
| **AMD** (older `radeon` driver) | Yes | No *Details* tab | – |
| **NVIDIA** | Yes | What NVIDIA's tools report, laid out the same way | NVIDIA's driver with `nvidia-smi` (and on X11 `nvidia-settings`), no password |

## Groups

With two or more GPUs, drives, network connections or batteries, their
group's page compares them: a card per device side by side, and for
drives and network their total read and write speeds, or download and
upload, in the header. ([The window](the-window.md#groups) says how
groups work in the sidebar.)

| Light | Dark |
|---|---|
| ![The GPUs group's page (light)](../screenshots/gpus-group-light.png) | ![The GPUs group's page (dark)](../screenshots/gpus-group-dark.png) |
| ![The Drives group's page (light)](../screenshots/drives-group-light.png) | ![The Drives group's page (dark)](../screenshots/drives-group-dark.png) |

## Administrator rights

Proccoli can show and do most things without a password. A few things
need administrator rights:

- detailed Intel graphics statistics, on most systems;
- ending, halting or changing the priority of other users' processes;
- drive activity of other users' processes;
- memory module details, on systems that don't report them otherwise.

At start-up Proccoli offers to unlock these, and you can say *Not Now*.
Each page also keeps its own button, and the main menu has *Show All
Details…*. To stop the offer at start-up, turn off Preferences → *System*
→ *Ask for Administrator Rights at Start-Up*.

When you agree, your system asks for your password, and Proccoli runs a
small helper as administrator. The helper does only these specific jobs
and checks everything it's asked to do. Reading memory module and Intel
graphics details keeps your password for a few minutes; ending, halting
or changing another user's process, and showing other users' drive
activity, ask for it every time. These features need Proccoli to be
**installed**: a copy run straight from the project folder leaves them
off, because its files can be changed without administrator rights.

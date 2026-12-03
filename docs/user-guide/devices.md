# Devices: processor, memory, drives, network, Bluetooth, battery and graphics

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

![The Processor page](../screenshots/processor-light.png)

Turn on *Logical CPUs* (in the toolbar) for one chart with a line per
core and a legend in the same space. In the legend, click a core to hide
or show its line, or right-click it to show only that core, and
right-click again for all; deselecting the last core shown brings them
all back. In a small window, hover over a core for its usage.

![Each core's usage](../screenshots/processor-each-core-light.png)

## Memory

Memory and swap usage, and the memory modules' type and speed (for
example "16.0 GB DDR4 @ 2667 MT/s"; on some systems that needs
[administrator rights](#administrator-rights)).

![The Memory page](../screenshots/memory-light.png)

## Drives

How busy the drive is, its read and write speeds, and totals.

![A drive's page](../screenshots/drive-light.png)

## Network

Download and upload speeds, and totals. Charts are scaled to the
connection's speed (Wi-Fi: its current rate), so the same traffic always
looks the same. With NetworkManager, a Wi-Fi connection shows its
network's name.

![A Wi-Fi connection's page](../screenshots/network-light.png)

## Bluetooth

Whether Bluetooth is on, and the devices connected to it: what each one
is (headphones, a mouse, a game controller…), how charged it is, and for
headphones and speakers, the sound format they use (*SBC*, *AAC*,
*aptX*, *LDAC*…). Devices appear and leave the list as they connect and
disconnect. The entry is in the *Network* section, and only on a
computer with Bluetooth.

At the top of the page, *Traffic* graphs how much the computer receives
and sends over Bluetooth, for all its devices together (music to your
headphones shows as *Sending*). *Batteries* draws each device's battery
over time, so you can see how fast your headphones or mouse run down; a
device keeps its line after it disconnects, and in the history from one
day to the next.

The sidebar shows how many devices are connected, and the lowest
battery among them, so you can see your headphones need charging without
opening the page. Its chart, and the *Bluetooth* card on the *Overview*,
show what's received and sent. Signal strength isn't shown: reading it needs
administrator rights.

Each connected device also gets its own entry beneath *Bluetooth*, while
it's connected. Its battery is the entry's chart, with the audio codec
and *Playing* while it's playing sound ("80 % · AAC · Playing"). A
device without a battery shows *Playing* or *Connected* instead. How
much each device sends and receives isn't shown: the computer counts
Bluetooth traffic for all devices together, which is the *Bluetooth*
entry's own chart. Click a device for its page: its battery over time,
and its *State*, *Kind*, *Audio Codec* and *Adapter*. When a device
disconnects, its entry goes, and if its page was open you're taken back
to *Bluetooth*. To keep one *Bluetooth* entry instead, turn *Bluetooth*
off in Preferences → *Sidebar* → *Groups*.

![A Bluetooth device's page, its entry beneath Bluetooth](../screenshots/bluetooth-device-light.png)

Proccoli never keeps a device's Bluetooth address. The history and
exports name a battery's line by the device's name.

![The Bluetooth page](../screenshots/bluetooth-light.png)

## Battery

Charge, power draw and the battery's health (its capacity now against
when new), if the computer has a battery.

![The Battery page](../screenshots/battery-light.png)

## Graphics cards

Each graphics card's page has its usage, video engines, video memory,
speed, power and temperature on its *Overview* tab.

![A GPU's Overview tab](../screenshots/gpu-light.png)

**Details:** on Intel, AMD and NVIDIA graphics, a *Details* tab adds the
card's own statistics. On an Intel GPU: per-engine charts, frequency,
power, memory bandwidth and interrupts. ⋮ → *Update Interval* sets how
often `intel_gpu_top` takes a reading.

![An Intel GPU's Details tab](../screenshots/gpu-intel-details-light.png)

On an AMD GPU, the *Details* tab reads the driver's own statistics, so it
needs no tool and no password: engines, memory, clocks, temperatures,
power, voltages and fan. On a processor with built-in AMD graphics it
also shows the processor's side: the package's power split into the
cores and the rest of the chip, the hottest core's temperature, and
what's holding the speed back (a power or temperature limit) under
*Power*. Its *Engines* chart counts only the apps Proccoli can see
(yours, or every app after *Show All Details*).

![An AMD GPU's Details tab](../screenshots/gpu-amd-details-light.png)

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

![A GPU's Processes tab](../screenshots/gpu-processes-light.png)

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

![The GPUs group's page](../screenshots/gpus-group-light.png)

![The Drives group's page](../screenshots/drives-group-light.png)

## Administrator rights

Proccoli can show and do most things without a password. A few things
need administrator rights:

- detailed Intel graphics statistics, on most systems;
- ending, halting or changing the priority of other users' processes;
- drive activity of other users' processes;
- memory module details, on systems that don't report them otherwise.

At startup Proccoli offers to unlock these, and you can say *Not Now*.
Each page also keeps its own button, and the main menu has *Show All
Details…*. To stop the offer at startup, turn off Preferences → *System*
→ *Ask for Administrator Rights at Startup*.

When you agree, your system asks for your password, and Proccoli runs a
small helper as administrator. The helper does only these specific jobs
and checks everything it's asked to do. Reading memory module and Intel
graphics details keeps your password for a few minutes; ending, halting
or changing another user's process, and showing other users' drive
activity, ask for it every time. These features need Proccoli to be
**installed**: a copy run straight from the project folder leaves them
off, because its files can be changed without administrator rights.

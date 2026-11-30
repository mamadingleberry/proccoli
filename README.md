# Proccoli

<img src="data/icons/hicolor/scalable/apps/io.github.mamadingleberry.Proccoli.svg" width="96" alt="Proccoli logo: a gauge whose needle is a broccoli">

*Process + broccoli.*

Proccoli is a system monitor for the Linux desktop. It shows what your
processor, memory, graphics card, drives, network and battery are doing,
which apps are using them, and what happened while you weren't looking.
It looks and works like **Resources**, the system monitor that ships with
Ubuntu, and adds detailed statistics for Intel, AMD and NVIDIA graphics.

> Proccoli was written with Claude (an AI assistant by Anthropic) in Claude Code, and is reviewed by its maintainer.

<img src="docs/screenshots/overview-light.png" width="49%" alt="The Overview: a live chart for each device (light)"> <img src="docs/screenshots/overview-dark.png" width="49%" alt="The Overview: a live chart for each device (dark)">

## At a glance

- **Every device on one page:** live charts, in sections, for the
  processor, memory, each graphics card, drive, network and battery.
- **Apps and processes:** who's using the processor, memory, drives and
  graphics; end, pause or reprioritise them.
- **Graphics in detail:** engines, clocks, power, memory and per-app use
  on Intel, AMD and NVIDIA.
- **A history that keeps recording:** graphs show the last minutes,
  hours or days, even from before you opened the window; times nothing
  was recording are shaded, never drawn as zero.
- **Light on your machine:** Lightweight Mode and an icons-only sidebar
  for small screens and old computers.
- **Yours to style:** light and dark, 25 styles and 21 color palettes,
  five of them safe for color blindness.

## How it fits together

Two programs: **`proccoli`** records in the background and keeps the
history; **`proccoli-gui`** is the window. A server needs only the first.

```mermaid
flowchart LR
    HW["Your devices"] --> R["proccoli<br/>the recorder"] --> H[("Its history")]
    R -- "live readings" --> W["proccoli-gui<br/>the window"]
    H --> W
    R --> T["proccoli --watch"]
```

## Requirements

- **Operating systems:** Ubuntu 24.04 or newer, Debian 13 or newer, or any
  recent Linux with GTK 4.10+, libadwaita 1.5+ and Python 3.10+; Wayland or X11.
- **Architectures:** x86_64, tested on Ubuntu 24.04. Nothing is compiled,
  so others with those libraries are expected to work.
- **Memory:** about 120 MiB for the window and 35 MiB for the background
  recorder; less in Lightweight Mode.
- **Disk:** a few MiB for Proccoli; its history is capped at 512 MiB by
  default (you choose the limit).
- **Packages:** `python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1`.
  Optional: `intel-gpu-tools` (Intel graphics details), NVIDIA's
  `nvidia-smi` (NVIDIA details), `pkexec` (actions that need an
  administrator). AMD graphics details need nothing extra.

## Install

From the project folder, at the release you want:

```sh
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1
git checkout v1.0.0
packaging/build-deb.sh
sudo apt install ./dist/proccoli_1.0.0_all.deb ./dist/proccoli-gui_1.0.0_all.deb
```

Or download both packages and `proccoli_1.0.0_SHA256SUMS` from the
[release page](https://github.com/mamadingleberry/proccoli/releases), check
them with `sha256sum -c proccoli_1.0.0_SHA256SUMS`, and install them with
`sudo apt install` the same way.

Proccoli then appears in your app grid. To try it without installing, run
`PYTHONPATH=src python3 -m proccoli --demo`: a made-up computer, every
page, nothing of yours. Updating, a server with only the recorder, and
uninstalling are in the [user guide](docs/user-guide/getting-started.md#installing).

## What you can do with it

**Find what's slowing your machine down.** The Overview lists the ten
busiest apps and processes beside the charts; click one to open it, or
open *Apps* and sort by *Processor* or *Memory*.

**See whether your graphics card is busy, and with what.** A GPU's
*Details* tab breaks its work down by engine, clock, power and memory;
*Processes* shows which apps are using it.

<img src="docs/screenshots/gpu-intel-details-light.png" width="49%" alt="A GPU's Details tab (light)"> <img src="docs/screenshots/gpu-intel-details-dark.png" width="49%" alt="A GPU's Details tab (dark)">

**See what happened while you were away.** Set the *Time Range* to an
hour, a day or your own range: the graphs fill from the history. Time
Proccoli wasn't running is shaded, and hovering says how long.

<img src="docs/screenshots/no-data-striped-light.png" width="49%" alt="Graphs with a striped stretch while Proccoli wasn't running (light)"> <img src="docs/screenshots/no-data-striped-dark.png" width="49%" alt="Graphs with a striped stretch while Proccoli wasn't running (dark)">

**Deal with a stuck process.** Right-click it in *Apps* or *Processes* to
end, kill, pause or continue it, or to change its priority (some need
your password).

<img src="docs/screenshots/processes-light.png" width="49%" alt="The Processes page (light)"> <img src="docs/screenshots/processes-dark.png" width="49%" alt="The Processes page (dark)">

**Keep it small.** Turn on Lightweight Mode (Preferences → System →
*Memory Use*): less than half the memory, with the charts on the
Overview. Or show the sidebar as icons only (F9 hides it).

<img src="docs/screenshots/lightweight-overview-light.png" width="49%" alt="The Overview in Lightweight Mode (light)"> <img src="docs/screenshots/lightweight-overview-dark.png" width="49%" alt="The Overview in Lightweight Mode (dark)">

**Watch from a terminal.** `proccoli --watch` shows the readings,
processes and logs in a terminal, over SSH too.

<img src="docs/screenshots/watch-overview-light.png" width="49%" alt="proccoli --watch in a terminal (light)"> <img src="docs/screenshots/watch-overview-dark.png" width="49%" alt="proccoli --watch in a terminal (dark)">

**Get the numbers out.** *Export Statistics* (the logo's menu) saves
this session, the last hour, day or week, or everything saved as CSV
files, one per device.

**Make it yours.** 25 styles and 21 palettes, five safe for color blindness.

<img src="docs/screenshots/style-high-contrast-light.png" width="49%" alt="The high-contrast styles with a color-blind palette (light)"> <img src="docs/screenshots/style-high-contrast-dark.png" width="49%" alt="The high-contrast styles with a color-blind palette (dark)">

## Privacy and safety

Everything stays on your computer: Proccoli sends nothing anywhere. Its
history and log are private to your user (`~/.local/state/proccoli/`).
It asks for your password only for actions that need an administrator,
such as ending another user's process or Intel's detailed statistics,
and says why each time.

## Help

- **The [user guide](docs/USER-GUIDE.md):** every page, preference,
  keyboard shortcut and file, and
  [troubleshooting](docs/user-guide/troubleshooting.md).
- **A problem or an idea:**
  [open an issue](https://github.com/mamadingleberry/proccoli/issues).
- **Security problems:** [SECURITY.md](SECURITY.md); **contributing:** [CONTRIBUTING.md](CONTRIBUTING.md).

## Not affiliated

Proccoli is an independent project, not affiliated with or endorsed by
Intel, AMD, NVIDIA, GNOME or the authors of Resources.

## License

[0BSD](LICENSE): use it for anything, no fee and no attribution required.

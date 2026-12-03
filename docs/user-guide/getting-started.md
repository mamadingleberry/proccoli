# Getting started

[User guide](../USER-GUIDE.md) › Getting started

What Proccoli is made of, what it needs, and how to install, update and
remove it.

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
`proccoli` package and use `proccoli --watch` ([In a terminal](terminal.md)).
To record for every user of a machine, one recorder can record for the
whole machine instead ([Files, privacy and recording for the whole
machine](files-and-privacy.md#recording-for-the-whole-machine)).

## Requirements

- **A recent Linux desktop:** Ubuntu 24.04 or newer, or Debian 13 or
  newer. Proccoli needs GTK 4.10 and libadwaita 1.5 or newer. It works on
  Wayland and on X11.
- **Python 3.10 or newer** with GTK bindings, all from the system's
  package manager:
  ```sh
  sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1
  ```
  The background recorder alone (`proccoli`) needs only `python3-gi`: no
  GTK, no desktop.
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
  - `gir1.2-soup-3.0` (already on GNOME desktops): the browser view
    ([In a browser](browser.md))

## Installing

Proccoli comes in two parts:

- **`proccoli-gui`:** the window.
- **`proccoli`:** the history and its background recorder. It needs no
  graphical libraries, so it can go on its own onto a server or any
  machine without a screen.

Installing `proccoli-gui` brings `proccoli` with it. Building the
packages needs `dpkg-deb` (on every Debian and Ubuntu system).

### The whole app

From the project folder:

```sh
packaging/build-deb.sh
sudo apt install ./dist/proccoli_1.7.1_all.deb ./dist/proccoli-gui_1.7.1_all.deb
```

Proccoli then appears in your app grid; from a terminal, the window is
`proccoli-gui`. The build also writes `dist/proccoli_1.7.1_SHA256SUMS`.
Packages downloaded from the
[release page](https://github.com/mamadingleberry/proccoli/releases) come
with it too: check them with `sha256sum -c proccoli_1.7.1_SHA256SUMS`
before installing them, since installing runs their scripts as
administrator. Installing over an older Proccoli keeps your history and
settings. Before 0.5.0 the recorder was called `proccoli-metrics` and
the window `proccoli`; installing 0.5.0 or later removes the old
`proccoli-metrics` package and switches its recorder over to the new
name. `proccoli` starts recording at once for everyone logged in, and at
every log-in after that.

### Only the recorder

On a machine without a screen, install only `proccoli` (build the
packages there, or build them elsewhere and copy the file over):

```sh
sudo apt install ./dist/proccoli_1.7.1_all.deb
proccoli --start-at-boot                 # optional: record from boot
proccoli --status                        # is it recording?
```

Its history is the same file the window uses, so installing the window
later shows everything recorded so far.

### Updating

Build again and install both packages it names at the end. A build
that isn't a tagged release gets a version of its own, such as
`1.7.1+dev.20261129T0900.1a2b3c4`, so apt replaces both packages
without `--reinstall`:

```sh
packaging/build-deb.sh
# then the line it prints, for example:
sudo apt install ./dist/proccoli_1.7.1+dev.20261129T0900.1a2b3c4_all.deb \
     ./dist/proccoli-gui_1.7.1+dev.20261129T0900.1a2b3c4_all.deb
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

To look around without your own data, `--demo` shows a made-up computer:
every page, from the processor to the apps and processes, with invented
devices and activity. Nothing it shows comes from your computer, and its
actions (ending a process, changing its priority) do nothing. Every
picture in this guide is the demo.

## Uninstalling

```sh
systemctl --user disable --now proccoli   # if you turned on background recording
sudo apt remove proccoli-gui proccoli   # if you installed the packages
sudo packaging/install.sh --uninstall  # if you used install.sh
```

To keep the recorder but remove the window: `sudo apt remove proccoli-gui`,
or `sudo packaging/install.sh --gui --uninstall`. Removing Proccoli never
deletes your history or settings; [Files Proccoli
keeps](files-and-privacy.md#files-proccoli-keeps) says where they are.

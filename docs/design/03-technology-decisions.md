# 3. Technology decisions

| Decision | Choice | Why |
|---|---|---|
| Language | Python 3 (system interpreter) + PyGObject | Same stack as intel_gpu_top_gui, so code can be reused directly. No build step and nothing from pip. |
| Toolkit | GTK ≥ 4.10, libadwaita ≥ 1.5 | `AdwOverlaySplitView`, `AdwBreakpoint`, `AdwToolbarView` (1.4) and `AdwDialog`, `AdwPreferencesDialog`, `AdwAboutDialog` (1.5). Ubuntu 24.04 ships 1.5 (with GTK 4.14 and GLib 2.80). `AdwShortcutsDialog` (1.8) is used when present. |
| Newer APIs | Only through `ui/compat.py` or a `hasattr` check | Ubuntu 24.04 is the floor, tested on a real machine since v0.2.0. `compat` has `spinner` (`Adw.Spinner`, 1.6, else `Gtk.Spinner`), `ensure_font_dpi` (libadwaita 1.5's `sp` breakpoints need a font DPI) and `without_css_variables` (GTK < 4.16 can't read `:root` variables). `app.signal_adder` picks GLib's Unix signal function. `test_static.PlatformFloorTest` rejects unguarded newer libadwaita classes. |
| UI definitions | Built in Python (not `.ui` files) | Simple to review and test, and avoids a GResource compile step. `.ui` files can be added later. |
| Graph drawing | Cairo `Gtk.DrawingArea`, one chart family in `ui/` | Pixel snapping and the hover crosshair come from intel_gpu_top_gui's `GraphView`; since Feature 3 every graph, the Intel Details tab's included, is the shared `Graph` ([§9.1](09.1-widgets.md)). |
| Settings | GSettings with an installed schema, plus an in-memory fallback | Mirrors Resources. The fallback makes running from a source checkout and testing easy. |
| Dependency injection | By hand, in one composition root (`context.py`, [§4.2](04-architecture-overview.md)) | No framework needed. Every OS service sits behind `System` and every file read behind `SysRoot`, so tests swap in fakes. |
| Two programs | A recorder (`proccoli`, a systemd user service, no Gtk) and a window (`proccoli-gui`), separate packages | The history keeps growing while no window is open, one process reads the hardware however many windows there are, and the recorder runs on a machine without a screen. `packaging/split.py` assigns each file to one package; a static test keeps the recorder free of the GUI. |
| A recorder for the whole machine | Optional: the same `proccoli`, run as `--system` by a system unit as a fixed `proccoli` user (not `DynamicUser`), its name on the system bus with a D-Bus policy, its settings in `/etc/proccoli/recorder.conf`, its history group-readable in `/var/lib/proccoli` ([Feature 25](features/feature-25-a-recorder-for-the-whole-machine.md)) | One history from boot whoever is logged in, without giving the recorder more rights than a user: no `CAP_SYS_PTRACE`, readings only to the `proccoli` group. |
| Terminal view | `proccoli --watch` in Python's own `curses`, in the recorder's package ([Feature 40](features/feature-40-a-terminal-watch-view.md)); a line per update with `--plain` or into a pipe; no colors | No new package, no Gtk; works over SSH and on a machine without a screen. |
| Browser view | `proccoli --web`, in the recorder's package: libsoup 3 on the GLib main loop, started by a systemd socket on `127.0.0.1` and gone when idle; live readings as Server-Sent Events (the recorder's JSON passed on); a page of plain HTML, JavaScript modules and a `<canvas>` chart ([Feature 16](features/feature-16-a-web-gui-hosted-locally.md)) | libsoup costs about 2 MB over Gio (Python's `http.server` with its thread, 7.7 MB) and is on every GNOME desktop; SSE is one-way plain HTTP that reconnects by itself; no framework, CDN or build step to keep up. |
| Recorder ↔ window | D-Bus on the session bus (`APP_ID.Metrics`): `Devices`, `Subscribe`, `Flush`, `AttachDetail` (a Unix file descriptor: a detail source the window started after the password), the `Readings` signal; JSON payloads. Beside them, the documented, versioned protocol (`Describe`, `Listen`, the `Message` signal: [PROTOCOL.md](PROTOCOL.md), Feature 43) that `--watch` and the browser view read | Already on every desktop, activatable (the bus starts the recorder), and per user. JSON carries `None` and nested snapshots, which `a{sv}` can't. Passing a descriptor lets the recorder read a privileged source it couldn't start (it can't show a password prompt). The protocol is plain JSON with a version, so readers in other languages or on other machines need none of Proccoli's classes; JSON Schema (`python3-jsonschema`, tests only) checks it. |
| History | SQLite (stdlib `sqlite3`), WAL, one writer by file lock; rolled up to minutes and hours, capped in size ([DESIGN_DB.md](DESIGN_DB.md)) | No server and no extra package; small appends and range reads are what SQLite does well. |
| Data collection | In the recorder: `/proc` and `/sys` reads on its main loop, plus subprocess readers for streaming tools. The window reads only processes | `/proc` reads are cheap. `intel_gpu_top` and the privileged helper stream JSON on a worker thread and hand results to the main loop with `GLib.idle_add`. |
| D-Bus | `Gio.DBusProxy` to NetworkManager (Wi-Fi name, connection type) and UPower (battery) | No extra packages; `gir1.2-nm` is not installed by default. |
| Hotplug | Periodic rescans (every few seconds) for drives and network interfaces | GUdev's introspection data isn't installed by default; it can replace the rescans later. |
| Privilege | `pkexec` + polkit policy + one helper script (`proccoli-helper`) | Same model as Resources. |

## Platforms

From `platforms` in [project-engineer.yml](../project-engineer.yml).
Proccoli is Python with no compiled parts, so it runs wherever its
libraries do; what's listed is what's promised.

| Platform | Status | Why |
|---|---|---|
| Ubuntu 24.04 and newer, x86_64 | Tested | The floor (GTK 4.14, libadwaita 1.5, GLib 2.80, PyGObject 3.48), on the maintainer's machine; the CI runs `make check` there |
| Debian 13 and newer, x86_64 | Expected to work | Newer GTK, libadwaita and Python than the floor; the `.deb` packages install as on Ubuntu |
| Any recent Linux with GTK 4.10+, libadwaita 1.5+, Python 3.10+ | Expected to work | Run from the checkout (`make run`) or installed by hand; not packaged |
| ARM (aarch64, a Raspberry Pi) | Out, for now | Nothing stops it, but no one has tested it and the GPU readers assume a PC's cards. The target, settled 2026-11-30: a Raspberry Pi 5 with Raspberry Pi OS (Debian 13) or Ubuntu 24.04, *expected to work* from Pi 5 fixtures and an arm64 CI run ([Feature 50](features/feature-50-arm-and-other-non-pci-hardware.md)) |
| Other operating systems (BSD, macOS, Windows) | Out | Every reading comes from Linux's `/proc` and `/sys` |

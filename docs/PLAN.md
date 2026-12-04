# Proccoli: Build Plan

The index of the plan. Work is tracked as **Features** (what Proccoli
should do) and **Bugs** (what it does wrong). A **Release** is a set of
built Features and fixed Bugs, shipped as a version tag. Each Feature
lists **what to create, in order**, with the test that proves each
piece.

**How these docs are kept:** this page and [DESIGN.md](DESIGN.md) are
indexes. Each feature, bug and release is its own file, linked below and
named after its number, so it can be opened directly:
`plan/features/feature-19-*.md`, `plan/bugs/bug-22-*.md`,
`plan/releases/v0.5.0.md`. Before features, work was planned as
milestones; those files are kept in `plan/archive/milestones/`
and linked from the release they shipped in. Read this page, then only
the files a change needs.

**Working rules for every feature and bug fix**

1. Write the test with (or before) the class. Domain and core code must be
   testable without a display.
2. Every `/proc` and `/sys` read goes through `SysRoot`, so its test uses a
   fixture tree under `tests/fixtures/`. Capture fixtures from real machines
   with `tests/fixtures/capture.sh`.
3. UI code gets a **smoke test**: build the widget and feed it a snapshot, on
   the headless Broadway backend (`GDK_BACKEND=broadway`, `make ui-test`).
   Visual checks use the screenshot script, `tests/ui/shoot.py`.
4. `make test` stays green at the end of every step; `make check` before
   saying it's done.
5. Commit at the end of every numbered step (when asked to commit).
6. Documenting and indexing features, bugs and releases: the
   `software-design` skill, *Tracking work*; each has a row in
   [work-log.csv](work-log.csv) from the moment it's asked for.

## Current state

- **Version:** v1.7.1 (the newest release: the *Bluetooth* card and
  entry chart the traffic, Bug 47; v1.7.0 brought each Bluetooth device
  in the sidebar, Feature 80).
- **Tests:** 1388, all passing on the headless display (`make ui-test`;
  on GTK 4.14, 3 skip because they need a window taller than the
  1024×768 headless screen; [why](plan/archive/milestones/M53-runs-on-ubuntu-24-04.md)).
  A plain `make test` runs the 1053 that need no display and skips the
  rest, so it never opens windows on your desktop.
- **Platforms:** x86_64; Ubuntu 24.04 (Python 3.12, GTK 4.14,
  libadwaita 1.5, GLib 2.80, PyGObject 3.48) is tested on a real 24.04
  machine since v0.2.0; Debian 13 and any recent Linux with the
  libraries are expected to work. Newer APIs go through the library's `ui.compat`
  or a `hasattr` check, and `tests/test_static.py` enforces this for
  libadwaita.

**Tools:**
- `tests/ui/shoot.py --real`: screenshots, including this machine's own
  devices and processes.
- `tests/ui/perf.py`: Proccoli's own CPU use.
- `tests/ui/dialog_memory.py`: whether a dialog gives its memory back (a real display).

## Open bugs

Found but not fixed. Each is fixed as its own change, with a regression test; each file has the cause and the steps, and links to its design note.

- [Bug 50: A screenshot run sometimes loses a scene](plan/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md)

Fixed: [1](plan/bugs/bug-01-graphs-stretch-old-points-after-a.md) (v0.4.0), [2](plan/bugs/bug-02-an-amd-apu-s-package-power.md) (v0.5.0), [3](plan/bugs/bug-03-an-amd-apu-s-graphics-memory.md) (v0.5.0), [4](plan/bugs/bug-04-amd-processes-video-memory-is-counted.md) (v0.5.0), [5](plan/bugs/bug-05-the-readme-installs-an-old-version.md) (v0.5.0), [6](plan/bugs/bug-06-an-amd-gpu-s-fdinfo-is.md) (v0.5.0), [7](plan/bugs/bug-07-the-collector-s-process-name-is.md) (v0.5.0), [8](plan/bugs/bug-08-lightweight-mode-froze-the-window-at.md) (v0.5.0), [9](plan/bugs/bug-09-a-window-s-graphs-miss-the.md) (v0.5.0), [10](plan/bugs/bug-10-the-lightweight-switch-shows-the-setting.md) (v0.5.0), [11](plan/bugs/bug-11-lightweight-mode-s-processor-and-memory.md) (v0.5.0), [12](plan/bugs/bug-12-a-test-started-the-installed-collector.md) (v0.5.0), [13](plan/bugs/bug-13-the-overview-s-tables-change-width.md) (v0.5.0), [14](plan/bugs/bug-14-after-restart-now-the-window-is.md) (v0.5.0), [15](plan/bugs/bug-15-a-second-recorder-waits-around-instead.md) (Bugs 15–16), [16](plan/bugs/bug-16-a-recorder-stopped-by-a-signal.md) (Bugs 15–16), [17](plan/bugs/bug-17-one-point-gaps-every-few-minutes.md) (Bugs 17, 19, 20), [19](plan/bugs/bug-19-an-idle-intel-gpu-s-overview.md) (Bugs 17, 19, 20), [20](plan/bugs/bug-20-a-chart-with-no-readings-is.md) (Bugs 17, 19, 20), [18](plan/bugs/bug-18-changing-the-time-range-shows-the.md) (v0.6.0), [21](plan/bugs/bug-21-an-nvidia-gpu-too-new-for.md) (v0.6.0), [22](plan/bugs/bug-22-the-window-freezes-after-unlocking-or.md) (v0.6.0), [23](plan/bugs/bug-23-preferences-and-other-dialogs-stack.md) (v0.7.0), [24](plan/bugs/bug-24-memory-grows-each-time-preferences-opens.md) (v0.7.0), [25](plan/bugs/bug-25-a-mismatched-install-starts-with-no-window.md) (v0.7.0), [26](plan/bugs/bug-26-about-1-mb-still-leaks-when-preferences-opens.md) (v0.8.0), [27](plan/bugs/bug-27-gtk-critical-when-a-details-view-takes-focus.md) (v0.9.0), [28](plan/bugs/bug-28-preferences-still-keeps-native-memory.md) (v0.9.0), [29](plan/bugs/bug-29-graphs-go-off-screen-when-an-info-line-wraps.md) (v0.9.0), [30](plan/bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md) (v0.10.0), [31](plan/bugs/bug-31-one-password-acts-on-any-process-for-minutes.md) (v0.10.0), [32](plan/bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md) (v0.10.0), [33](plan/bugs/bug-33-the-switch-to-extension-shares-window-titles.md) (v0.10.0), [34](plan/bugs/bug-34-process-names-and-device-text-read-as-markup.md) (v0.10.0), [35](plan/bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md) (v1.0.0), [36](plan/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md) (v1.1.0), [37](plan/bugs/bug-37-exports-are-readable-by-other-users.md) (v1.1.0), [38](plan/bugs/bug-38-proccoli-system-status-reads-your-own-history.md) (v1.1.0), [39](plan/bugs/bug-39-palette-colors-too-close-or-too-faint.md) (v1.1.0), [40](plan/bugs/bug-40-ui-wording-slips.md) (v1.1.0), [41](plan/bugs/bug-41-a-graphs-fit-test-fails-at-random.md) (v1.1.0), [42](plan/bugs/bug-42-eleven-built-features-are-still-open-in-the.md) (v1.2.0), [43](plan/bugs/bug-43-an-exports-database-copy-is-readable-by-other.md) (v1.3.0), [44](plan/bugs/bug-44-a-test-run-replaces-the-releases-packages.md) (v1.4.0), [45](plan/bugs/bug-45-proccoli-url-prints-an-address-that-doesnt-open.md) (v1.4.1), [46](plan/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md) (v1.6.0), [47](plan/bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md) (v1.7.1).

Fixed, not released yet (in [Unreleased](plan/releases/unreleased.md)): [Bug 48: Another user can reuse the browser view's sign-in](plan/bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md), [Bug 49: Refused requests keep the browser view from going idle](plan/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md)


## Open spikes

Questions answered by research rather than code; each ends with the user's decision.

- [Spike 22: A battery full below 100%](plan/spikes/spike-22-a-battery-full-below-100.md)
- [Spike 24: Ctrl+Q doesn't always quit](plan/spikes/spike-24-ctrl-q-doesnt-always-quit.md)
- [Spike 25: Every component can be swapped over time](plan/spikes/spike-25-every-component-can-be-swapped-over-time.md): every part remembered over the machine's life; a dedicated database design and GUI design analysis

Answered: [1](plan/spikes/spike-01-security-root-sudo-and-privilege-escalation.md) (fix the High and Medium findings: Bugs 30–32), [2](plan/spikes/spike-02-security-a-second-review-beyond-root.md) (fix them all: Bugs 33–34, Feature 58), [4](plan/spikes/spike-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md) (the 1.0.0 scope: Features 7, 63–65), [6](plan/spikes/spike-06-security-review.md) (one Low finding, fixed: Bug 43), [7](plan/spikes/spike-07-standards-audit.md) (every failure fixed in the audit), [8](plan/spikes/spike-08-standards-audit.md) (one failure, fixed in the audit), [5](plan/spikes/spike-05-standards-audit.md) (every failure fixed in the audit), [9](plan/spikes/spike-09-licensing-check.md) (nothing to fix), [10](plan/spikes/spike-10-standards-audit.md) (one failure, fixed in the audit), [11](plan/spikes/spike-11-bluetooth-monitoring-and-metrics.md) (a Bluetooth page: Features 76–77), [12](plan/spikes/spike-12-refactoring-audit.md) (light refactoring done; Features 78–79, and Feature 46's step 5), [13](plan/spikes/spike-13-standards-audit.md) (four doc gaps, fixed), [14](plan/spikes/spike-14-licensing-check.md) (nothing to fix), [15](plan/spikes/spike-15-standards-audit.md) (nothing to fix), [16](plan/spikes/spike-16-licensing-check.md) (nothing to fix), [17](plan/spikes/spike-17-standards-audit.md) (nothing to fix), [18](plan/spikes/spike-18-licensing-check.md) (nothing to fix), [19](plan/spikes/spike-19-standards-audit.md) (nothing to fix), [20](plan/spikes/spike-20-security-review.md) (the browser view's sign-in, fixed: Bugs 48–49), [21](plan/spikes/spike-21-refactoring-audit.md) (light refactoring only), [23](plan/spikes/spike-23-standards-audit.md) (two stale test-file names, fixed in the audit).

## Features

Designed but not built. Each ships in the next release once it's built.

- [Feature 17: The Web GUI for machines on the local network (brainstorm)](plan/features/feature-17-the-web-gui-for-machines-on.md): several machines read over SSH; the hub reachable from a phone with TLS (settled; ready after 16)
- [Feature 43: A versioned readings protocol](plan/features/feature-43-a-versioned-readings-protocol.md): refactor, medium to large; the recorder's readings as a documented, versioned format any reader can use (the protocol, `--watch` and the browser view built; the window next)
- [Feature 44: One recorder client for every reader](plan/features/feature-44-one-recorder-client-for-every-reader.md): refactor, medium; one GLib-only client of the recorder for the window, `--watch` and the web server, over D-Bus or SSH
- [Feature 45: A package per program](plan/features/feature-45-a-package-per-program.md): refactor, medium; `recorder/`, `watch/`, `web/`, `ui/` each with its own `main`; the install split by package
- [Feature 46: Display-free views shared by every front end](plan/features/feature-46-display-free-views-shared-by-every-front-end.md): refactor, medium to large; ticks, time ranges, columns and summaries in a `views/` package the window, `--watch` and the Web GUI share
- [Feature 47: History reading and writing apart](plan/features/feature-47-history-reading-and-writing-apart.md): refactor, medium; `HistoryWriter` for the recorder, `HistoryReader` for everyone else; no writer in the window
- [Feature 48: The window reads only from a recorder](plan/features/feature-48-the-window-reads-only-from-a-recorder.md): refactor, large; `--demo` and tests through a recorder too; the window's local-device path goes
- [Feature 50: ARM and other non-PCI hardware](plan/features/feature-50-arm-and-other-non-pci-hardware.md): refactor, large; GPUs on any bus, names from the devicetree, frequency per cluster, fixtures from a Raspberry Pi 5 and an arm64 CI run
- [Feature 51: Layered settings for every program](plan/features/feature-51-layered-settings-for-every-program.md): refactor, medium; the machine file, the person's settings and the defaults in layers; works without dconf
- [Feature 52: One process sampler for every front end](plan/features/feature-52-one-process-sampler-for-every-front-end.md): refactor, medium; a GObject-free `ProcessSampler` the window, `--watch` and the Web GUI wrap
- [Feature 53: A history per machine, with schema migrations](plan/features/feature-53-a-history-per-machine-with-schema-migrations.md): refactor, medium; the machine recorded in each history; numbered, tested migrations
- [Feature 71: The user guide to the new guide and screenshot standards](plan/features/feature-71-the-user-guide-to-the-new-guide-and.md): the UI paths for screenshot refreshes; the chapters in the standard's order
- [Feature 73: Datadog-like monitoring in the Web GUI](plan/features/feature-73-datadog-like-monitoring-in-the-web-gui.md): after Feature 16; dashboards, alerts as desktop notifications from the recorder, per-app history and an events timeline, for one computer
- [Feature 78: Smaller test modules with shared UI test setup](plan/features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md): no test module over 600 lines; the UI tests' setup in one place
- [Feature 79: Oversized source modules and functions split](plan/features/feature-79-oversized-source-modules-and-functions-split.md): after 78; no module over 600 lines or function over 60 (`graph.py` with 46, the history store with 47)
- [Feature 81: The mamadingleberry-app library as a dependency](plan/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md): refactor, medium; the migration's first step: `proccoli` and `proccoli-gui` depend on a `mamadingleberry-app` package (built; CI and the install steps wait on access to the library)
- [Feature 84: Charts, rows, ranges and the toolbar from the shared library](plan/features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md): refactor, medium; the migration's step M4, a piece at a time with a build after each
- [Feature 85: Previously seen Bluetooth devices and their history](plan/features/feature-85-previously-seen-bluetooth-devices-and-their-history.md): medium to large; every device that has connected kept in the history, with its readings; shown when not connected
- [Feature 86: None, one and several of each part in the demo and tests](plan/features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md): medium to large; the demo and tests for none, one and several of each part, and swaps; first of Spike 25's Features
- [Feature 87: Part identity for each kind](plan/features/feature-87-part-identity-for-each-kind.md): medium; each reader reports a hashed identity and a model; replaces Feature 49
- [Feature 88: Parts and roles in the history](plan/features/feature-88-parts-and-roles-in-the-history.md): large; `part`, `role` and `fitting` tables, schema 3, in the library's history database; after Feature 53 and the migration's M6
- [Feature 89: Past parts and swaps in the window](plan/features/feature-89-past-parts-and-swaps-in-the-window.md): medium to large; *Previously Installed*, swap markers, a removed part's page, *Forget…*, *Rename…*
- [Feature 90: The sidebar meter from the app library](plan/features/feature-90-the-sidebar-meter-from-the-app-library.md): small; built, its build waits for the library's meter fix to be merged

Built: [1](plan/features/feature-01-lightweight-mode.md) (v0.3.0), [2](plan/features/feature-02-metrics-history-in-a-sqlite-database.md) (v0.3.0), [3](plan/features/feature-03-intel-details-graphs-on-the-shared.md) (v0.3.0), [4](plan/features/feature-04-one-chart-family-everywhere.md) (v0.3.0), [5](plan/features/feature-05-switch-to-any-running-app.md) (v0.3.0), [6](plan/features/feature-06-update-interval-instead-of-refresh-speed.md) (v0.3.0), [8](plan/features/feature-08-lightweight-mode-small-charts-on-the.md) (v0.5.0), [9](plan/features/feature-09-custom-graph-time-range.md) (v0.5.0), [10](plan/features/feature-10-shade-the-time-proccoli-wasn-t.md) (v0.4.0), [12](plan/features/feature-12-a-graph-toolbar.md) (v0.5.0), [13](plan/features/feature-13-record-the-history-in-the-background.md) (v0.5.0), [14](plan/features/feature-14-exported-statistics-describe-their-devices.md) (v0.5.0), [15](plan/features/feature-15-separate-installs-proccoli-metrics-and-proccoli.md) (v0.5.0), [24](plan/features/feature-24-docs-as-indexes-with-one-file.md) (v0.9.0), [20](plan/features/feature-20-preferences-in-named-sections.md) (v0.9.0), [22](plan/features/feature-22-recording-from-boot.md) (v0.9.0), [26](plan/features/feature-26-releases-and-features.md) (v0.6.0), [27](plan/features/feature-27-uml-and-database-design-docs.md) (v0.6.0), [28](plan/features/feature-28-voice-and-audience.md) (v0.6.0), [29](plan/features/feature-29-engineering-skills.md) (v0.6.0), [34](plan/features/feature-34-f1-and-f2-shortcuts.md) (v0.6.0), [21](plan/features/feature-21-refactoring-candidates.md) (v0.6.0), [11](plan/features/feature-11-a-shorter-friendlier-readme.md) (v0.6.0), [18](plan/features/feature-18-overview-pages-for-groups-of-devices.md) (v0.6.0), [32](plan/features/feature-32-graph-type-per-sidebar-entry.md) (v0.6.0), [38](plan/features/feature-38-cheaper-test-runs.md) (v0.7.0), [30](plan/features/feature-30-network-graphs-scaled-to-link-speed.md) (v0.7.0), [31](plan/features/feature-31-sidebar-style-in-preferences-lists-every-mode.md) (v0.7.0), [36](plan/features/feature-36-meters-on-collapsed-groups.md) (v0.7.0), [37](plan/features/feature-37-software-prototype-skill.md) (v0.7.0), [39](plan/features/feature-39-group-bars-per-group-with-names.md) (v0.7.0), [41](plan/features/feature-41-a-work-log.md) (v0.8.0), [40](plan/features/feature-40-a-terminal-watch-view.md) (v0.8.0), [33](plan/features/feature-33-pane-graphs-sized-as-a-group.md) (v0.9.0), [35](plan/features/feature-35-optional-sidebar-groups.md) (v0.9.0), [19](plan/features/feature-19-the-window-reads-nothing-proccoli-metrics.md) (19a–b v0.5.0, 19c the next release), [23](plan/features/feature-23-icons-only-on-narrow-windows.md) (v0.9.0), [42](plan/features/feature-42-a-group-s-only-device-on-its-own.md) (v0.9.0), [54](plan/features/feature-54-a-work-log-analysis-tool.md) (v0.9.0), [55](plan/features/feature-55-engineering-skills-in-their-own-repository.md) (v0.9.0), [56](plan/features/feature-56-graphs-in-sections-on-every-page.md) (v0.9.0), [57](plan/features/feature-57-no-data-overlays.md) (v0.9.0), [25](plan/features/feature-25-a-recorder-for-the-whole-machine.md) (25.1–25.2 v0.9.0, the rest v0.10.0), [58](plan/features/feature-58-hardening-and-verifiable-releases.md) (v0.10.0), [59](plan/features/feature-59-a-sleeker-logo.md) (v0.10.0), [60](plan/features/feature-60-about-proccoli-says-what-it-does-now.md) (v1.0.0), [61](plan/features/feature-61-remove-switch-to.md) (v1.0.0), [62](plan/features/feature-62-a-hand-cursor-on-everything-clickable.md) (v1.0.0), [7](plan/features/feature-07-export-statistics-for-the-session-or.md) (v1.0.0), [64](plan/features/feature-64-a-picture-of-proccoli-watch.md) (v1.0.0), [65](plan/features/feature-65-man-pages.md) (v1.0.0), [63](plan/features/feature-63-the-user-docs-for-1-0-0.md) (v1.0.0), [66](plan/features/feature-66-demo-mode-shows-every-page.md) (v1.1.0), [67](plan/features/feature-67-every-screenshot-in-light-and-dark.md) (v1.1.0), [68](plan/features/feature-68-the-user-guide-in-topic-pages.md) (v1.1.0), [70](plan/features/feature-70-the-software-engineering-1-11-0-standards.md) (v1.1.0), [72](plan/features/feature-72-one-light-picture-per-scene-pairs-only-for.md) (v1.2.0), [74](plan/features/feature-74-lightweight-mode-shows-only-overview-apps-and-processes.md) (v1.3.0), [16](plan/features/feature-16-a-web-gui-hosted-locally.md) (v1.4.0), [75](plan/features/feature-75-the-user-guide-from-the-app.md) (v1.5.0), [76](plan/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md) (v1.6.0), [77](plan/features/feature-77-bluetooth-traffic-graph-and-history.md) (v1.6.0), [80](plan/features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md) (v1.7.0).

Built, not released yet (in [Unreleased](plan/releases/unreleased.md)): [Feature 82: The basic modules and logging from the shared library](plan/features/feature-82-the-basic-modules-and-logging-from-the-shared.md), [Feature 83: Colors, styles and settings from the shared library](plan/features/feature-83-colors-styles-and-settings-from-the-shared-library.md).

Cancelled: [49](plan/features/feature-49-stable-device-identity.md) (replaced by Features 87 and 88, from Spike 25), [69](plan/features/feature-69-a-shared-app-library.md) (moved to `mamadingleberry-app`).

## Releases

Each release file has its description (also the tag message and the
GitHub release notes), its Features and Bugs, and the archived milestones
it shipped. Newest first.

- 🚧 [Unreleased](plan/releases/unreleased.md): a safer browser-view sign-in
- ✅ [v1.7.1](plan/releases/v1.7.1.md) (2026-12-02): the *Bluetooth* card and entry chart the traffic
- ✅ [v1.7.0](plan/releases/v1.7.0.md) (2026-12-02): each Bluetooth device in the sidebar, with its battery
- ✅ [v1.6.0](plan/releases/v1.6.0.md) (2026-12-02): a *Bluetooth* page with traffic and battery history; *Help*'s README offline
- ✅ [v1.5.0](plan/releases/v1.5.0.md) (2026-11-30): Help opens the user guide for your version, offline
- ✅ [v1.4.1](plan/releases/v1.4.1.md) (2026-11-30): `proccoli --url` gives an address that opens
- ✅ [v1.4.0](plan/releases/v1.4.0.md) (2026-11-30): Proccoli in a browser on this computer; test runs leave built packages alone
- ✅ [v1.3.0](plan/releases/v1.3.0.md) (2026-11-30): Lightweight Mode with only the Overview, Apps and Processes; an export's database copy only you can read
- ✅ [v1.2.0](plan/releases/v1.2.0.md) (2026-11-30): one light picture of each thing in the README and the user guide; the work log agrees with the plan
- ✅ [v1.1.0](plan/releases/v1.1.0.md) (2026-11-29): a demo with every page; every picture in light and dark; the user guide in topic pages; exports only you can read; palette, Overview and wording fixes
- ✅ [v1.0.0](plan/releases/v1.0.0.md) (2026-11-29): export any part of the history, man pages, a complete user guide, About that says what Proccoli does, a hand cursor; Switch To removed
- ✅ [v0.10.0](plan/releases/v0.10.0.md) (2026-11-29): a recorder for the whole machine, security fixes and hardening, verifiable releases, a sleeker logo that suits color blindness
- ✅ [v0.9.0](plan/releases/v0.9.0.md) (2026-11-29): graphs in sections on every page, No Data overlays, graphs sized as a group, optional sidebar groups, Intel GPU Details again, Icons Only on narrow windows, no group for a single device
- ✅ [v0.8.0](plan/releases/v0.8.0.md) (2026-11-28): `proccoli --watch` in three tabs with systemd's lines, a work log, the last dialog memory leaks
- ✅ [v0.7.0](plan/releases/v0.7.0.md) (2026-11-28): network graphs at the link speed, sidebar modes in Preferences, bars and names on collapsed groups, dialog and install fixes
- ✅ [v0.6.0](plan/releases/v0.6.0.md) (2026-11-28): sidebar groups, a Graph Type per entry, Preferences in six pages, recording from boot, a steadier window
- ✅ [v0.5.0](plan/releases/v0.5.0.md) (2026-11-25): the background recorder `proccoli` and the window `proccoli-gui`; AMD statistics; the graph toolbar
- ✅ [v0.4.0](plan/releases/v0.4.0.md) (2026-11-24): honest graph time; the time Proccoli wasn't running is shaded
- ✅ [v0.3.0](plan/releases/v0.3.0.md) (2026-11-24): the SQLite history, one chart family, Update Interval, Lightweight Mode
- ✅ [v0.2.0](plan/releases/v0.2.0.md) (2026-11-23): Ubuntu 24.04, NVIDIA, GPU detection, the icons-only sidebar
- ✅ [v0.1.0](plan/releases/v0.1.0.md) (2026-11-23): the window, a page per device, the Overview

Other history: [early deviations from the first plan](plan/early-deviations.md).

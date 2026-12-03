# Proccoli: Design

How Proccoli is put together: what it copies from Resources, where it
deliberately differs (the swappable GPU page), the layers of the
application, and the classes in each layer. [PLAN.md](PLAN.md) gives the
order in which to build it.

**How these docs are kept:** this page is an index. Each section is its
own file under `design/` (a long section is split by subsection:
`design/09.2-*.md`), and each feature's and bug's design note is
`design/features/feature-19-*.md` or `design/bugs/bug-22-*.md`, numbered like
the plan. Read this page, then only the sections a change touches.

**Start here:** [DESIGN_UML.md](design/DESIGN_UML.md) (the programs,
packages and main classes), [DESIGN_DB.md](design/DESIGN_DB.md) (the
history database and the other files kept),
[DESIGN_SYSTEM.md](design/DESIGN_SYSTEM.md) (colors, styles, palettes,
the logo and UI wording), [DESIGN_API.md](design/DESIGN_API.md) (the
command lines, the D-Bus interface, the helper and the export files) and
[DESIGN_SECURITY.md](design/DESIGN_SECURITY.md) (rights, trust boundaries
and threats). All five are kept current: a change that alters what one
shows updates it in the same change.

**The readings protocol:** [PROTOCOL.md](design/PROTOCOL.md), the
recorder's documented, versioned messages for any reader.

Diagrams use [Mermaid](https://mermaid.js.org/), which GitHub renders.

**The name.** Proccoli is a portmanteau of *process* and *broccoli*.

## Contents

- [1. Goals and non-goals](design/01-goals-and-non-goals.md)
- [2. Prior art: what Resources does, and what Proccoli changes](design/02-prior-art.md)
- [3. Technology decisions](design/03-technology-decisions.md)
- [4. Architecture overview](design/04-architecture-overview.md)
- [5. Core layer](design/05-core-layer.md)
- [6. Devices layer: monitors and snapshots](design/06-devices-layer-monitors-and-snapshots.md)
- [7. The GPU carve-out](design/07-the-gpu-carve-out.md)
  - [7.1 Roles: summary and detail sources](design/07.1-roles-summary-and-detail-sources.md)
  - [7.2 The controller](design/07.2-the-controller.md)
  - [7.3 The page](design/07.3-the-page.md)
  - [7.4 Backend selection](design/07.4-backend-selection.md)
  - [7.5 AMD (v0.5.0)](design/07.5-amd.md)
- [8. Processes and Apps](design/08-processes-and-apps.md)
- [9. UI layer](design/09-ui-layer.md)
  - [9.1 Widgets](design/09.1-widgets.md)
  - [9.2 Window behaviour (mirrors Resources)](design/09.2-window-behaviour.md)
  - [9.3 Appearance](design/09.3-appearance.md)
  - [9.4 Optional authentication at launch](design/09.4-optional-authentication-at-launch.md)
  - [9.5 Sidebar preferences](design/09.5-sidebar-preferences.md)
  - [9.6 Overview page (v0.1.0; Lightweight Mode Feature 8)](design/09.6-overview-page.md)
  - [9.7 Error pages (v0.2.0)](design/09.7-error-pages.md)
- [10. Runtime flow](design/10-runtime-flow.md)
- [11. Cross-cutting concerns](design/11-cross-cutting-concerns.md)
- [12. Open decisions](design/12-open-decisions.md)
- [13. Features, Bugs and Releases](design/13-features-bugs-and-releases.md)

## Features' design notes

**Data:** [work-log.csv](work-log.csv) has a row per Feature and Bug: when it was logged and finished, its release, complexity, time, tokens and estimated cost (`software-design`, *The work log*).

Each feature's design note, which links its plan side (steps, status). ✅ built, 🚧 in progress, 💡 not yet, ✖ dropped.

- ✅ [Feature 1: Lightweight mode (minimal memory)](design/features/feature-01-lightweight-mode.md)
- ✅ [Feature 2: Metrics history in a SQLite database](design/features/feature-02-metrics-history-in-a-sqlite-database.md)
- ✅ [Feature 3: Intel Details graphs on the shared chart code](design/features/feature-03-intel-details-graphs-on-the-shared.md)
- ✅ [Feature 4: One chart family everywhere](design/features/feature-04-one-chart-family-everywhere.md)
- ✅ [Feature 5: Switch To any running app (removed by Feature 61)](design/features/feature-05-switch-to-any-running-app.md)
- ✅ [Feature 6: Update Interval instead of Refresh Speed](design/features/feature-06-update-interval-instead-of-refresh-speed.md)
- ✅ [Feature 7: Export any part of the history](design/features/feature-07-export-any-part-of-the-history.md)
- ✅ [Feature 8: Lightweight Mode: small charts on the Overview, a minimal sidebar](design/features/feature-08-lightweight-mode-small-charts-on-the.md)
- ✅ [Feature 9: Custom graph time range](design/features/feature-09-custom-graph-time-range.md)
- ✅ [Feature 10: Shade the time Proccoli wasn't running](design/features/feature-10-shade-the-time-proccoli-wasn-t.md)
- ✅ [Feature 11: A shorter, friendlier README](design/features/feature-11-a-shorter-friendlier-readme.md)
- ✅ [Feature 12: A graph toolbar](design/features/feature-12-a-graph-toolbar.md)
- ✅ [Feature 13: Record the history in the background](design/features/feature-13-record-the-history-in-the-background.md)
- ✅ [Feature 14: Exported statistics describe their devices](design/features/feature-14-exported-statistics-describe-their-devices.md)
- ✅ [Feature 15: Separate installs: `proccoli` and `proccoli-gui`](design/features/feature-15-separate-installs-proccoli-and-proccoli-gui.md)
- ✅ [Feature 16: A Web GUI, hosted locally (brainstorm)](design/features/feature-16-a-web-gui-hosted-locally.md)
- 💡 [Feature 17: The Web GUI for machines on the local network (brainstorm)](design/features/feature-17-the-web-gui-for-machines-on.md)
- ✅ [Feature 18: Overview pages for groups of devices](design/features/feature-18-overview-pages-for-groups-of-devices.md)
- ✅ [Feature 19: The window reads nothing: `proccoli` serves every reading](design/features/feature-19-the-window-reads-nothing-proccoli-serves.md)
- ✅ [Feature 20: Preferences in named sections](design/features/feature-20-preferences-in-named-sections.md)
- ✅ [Feature 21: Refactoring candidates](design/features/feature-21-refactoring-candidates.md)
- ✅ [Feature 22: Recording from boot (lingering)](design/features/feature-22-recording-from-boot.md)
- ✅ [Feature 23: Icons Only on narrow windows](design/features/feature-23-icons-only-on-narrow-windows.md)
- ✅ [Feature 24: The docs as short indexes, with one file per topic](design/features/feature-24-docs-as-indexes-with-one-file.md)
- ✅ [Feature 25: A recorder for the whole machine](design/features/feature-25-a-recorder-for-the-whole-machine.md)
- ✅ [Feature 26: Releases and Features instead of Milestones and Ideas](design/features/feature-26-releases-and-features.md)
- ✅ [Feature 27: Always-current UML and database design docs](design/features/feature-27-uml-and-database-design-docs.md)
- ✅ [Feature 28: VOICE.md and AUDIENCE.md](design/features/feature-28-voice-and-audience.md)
- ✅ [Feature 29: General engineering skills under a Proccoli skill](design/features/feature-29-engineering-skills.md)
- ✅ [Feature 30: Network sidebar graphs scaled to the link speed](design/features/feature-30-network-graphs-scaled-to-link-speed.md)
- ✅ [Feature 31: Preferences' Sidebar Style lists every mode](design/features/feature-31-sidebar-style-in-preferences-lists-every-mode.md)
- ✅ [Feature 32: Graph Type, per sidebar entry](design/features/feature-32-graph-type-per-sidebar-entry.md)
- ✅ [Feature 33: A page's graphs sized as a group](design/features/feature-33-pane-graphs-sized-as-a-group.md)
- ✅ [Feature 34: F2 for Preferences, F1 for Keyboard Shortcuts](design/features/feature-34-f1-and-f2-shortcuts.md)
- ✅ [Feature 35: Optional sidebar groups](design/features/feature-35-optional-sidebar-groups.md)
- ✅ [Feature 36: Meters on collapsed groups](design/features/feature-36-meters-on-collapsed-groups.md)
- ✅ [Feature 37: The `software-prototype` skill](design/features/feature-37-software-prototype-skill.md)
- ✅ [Feature 38: Cheaper test runs](design/features/feature-38-cheaper-test-runs.md)
- ✅ [Feature 39: Group bars per group, with names](design/features/feature-39-group-bars-per-group-with-names.md)
- ✅ [Feature 40: `proccoli --watch`, a terminal view in three tabs](design/features/feature-40-a-terminal-watch-view.md)
- ✅ [Feature 41: A work log of every Feature and Bug](design/features/feature-41-a-work-log.md)
- ✅ [Feature 42: A group's only device shown on its own](design/features/feature-42-a-group-s-only-device-on-its-own.md)
- ✅ [Feature 54: A work-log analysis tool](design/features/feature-54-a-work-log-analysis-tool.md)
- ✅ [Feature 55: Engineering skills in their own repository](design/features/feature-55-engineering-skills-in-their-own-repository.md)
- ✅ [Feature 56: Graphs in sections on every page](design/features/feature-56-graphs-in-sections-on-every-page.md)
- ✅ [Feature 57: No Data overlays wherever a graph has nothing to show](design/features/feature-57-no-data-overlays.md)
- ✅ [Feature 58: Hardening and verifiable releases](design/features/feature-58-hardening-and-verifiable-releases.md)
- ✅ [Feature 59: A sleeker logo](design/features/feature-59-a-sleeker-logo.md)
- ✅ [Feature 60: About Proccoli says what it does now](design/features/feature-60-about-proccoli-says-what-it-does-now.md)
- ✅ [Feature 61: Remove Switch To](design/features/feature-61-remove-switch-to.md)
- ✅ [Feature 62: A hand cursor on everything clickable](design/features/feature-62-a-hand-cursor-on-everything-clickable.md)
- ✅ [Feature 63: The user docs for 1.0.0](design/features/feature-63-the-user-docs-for-1-0-0.md)
- ✅ [Feature 64: A picture of proccoli --watch](design/features/feature-64-a-picture-of-proccoli-watch.md)
- ✅ [Feature 65: Man pages](design/features/feature-65-man-pages.md)
- ✅ [Feature 66: Demo mode shows every page](design/features/feature-66-demo-mode-shows-every-page.md)
- ✅ [Feature 67: Every screenshot in light and dark, with color-blind palettes](design/features/feature-67-every-screenshot-in-light-and-dark.md) (pairs since narrowed by Feature 72)
- ✅ [Feature 68: The user guide in topic pages, showing everything](design/features/feature-68-the-user-guide-in-topic-pages.md)
- ✖ [Feature 69: A shared app library: mamadingleberry-app (cancelled: moved to mamadingleberry-app)](design/features/feature-69-a-shared-app-library.md)
- ✅ [Feature 70: Proccoli on the software-engineering 1.11.0 standards](design/features/feature-70-the-software-engineering-1-11-0-standards.md)
- ✅ [Feature 72: One light picture per scene, pairs only for Appearance](design/features/feature-72-one-light-picture-per-scene-pairs-only-for.md)
- 🚧 [Feature 43: A versioned readings protocol](design/features/feature-43-a-versioned-readings-protocol.md)
- 🚧 [Feature 44: One recorder client for every reader](design/features/feature-44-one-recorder-client-for-every-reader.md)
- 💡 [Feature 45: A package per program](design/features/feature-45-a-package-per-program.md)
- 💡 [Feature 46: Display-free views shared by every front end](design/features/feature-46-display-free-views-shared-by-every-front-end.md)
- 💡 [Feature 47: History reading and writing apart](design/features/feature-47-history-reading-and-writing-apart.md)
- 💡 [Feature 48: The window reads only from a recorder](design/features/feature-48-the-window-reads-only-from-a-recorder.md)
- 💡 [Feature 49: Stable device identity](design/features/feature-49-stable-device-identity.md)
- 💡 [Feature 50: ARM and other non-PCI hardware](design/features/feature-50-arm-and-other-non-pci-hardware.md)
- 💡 [Feature 51: Layered settings for every program](design/features/feature-51-layered-settings-for-every-program.md)
- 💡 [Feature 52: One process sampler for every front end](design/features/feature-52-one-process-sampler-for-every-front-end.md)
- 💡 [Feature 53: A history per machine, with schema migrations](design/features/feature-53-a-history-per-machine-with-schema-migrations.md)
- 💡 [Feature 71: The user guide to the new guide and screenshot standards](design/features/feature-71-the-user-guide-to-the-new-guide-and.md)
- 💡 [Feature 73: Datadog-like monitoring in the Web GUI](design/features/feature-73-datadog-like-monitoring-in-the-web-gui.md)
- ✅ [Feature 74: Lightweight Mode shows only Overview, Apps and Processes](design/features/feature-74-lightweight-mode-shows-only-overview-apps-and-processes.md)
- ✅ [Feature 75: The user guide from the app](design/features/feature-75-the-user-guide-from-the-app.md)
- ✅ [Feature 76: A Bluetooth page with its devices and batteries](design/features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md)
- ✅ [Feature 77: Bluetooth traffic graph and history](design/features/feature-77-bluetooth-traffic-graph-and-history.md)
- 💡 [Feature 78: Smaller test modules with shared UI test setup](design/features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md)
- 💡 [Feature 79: Oversized source modules and functions split](design/features/feature-79-oversized-source-modules-and-functions-split.md)
- ✅ [Feature 80: Bluetooth devices beneath their adapter in the sidebar](design/features/feature-80-bluetooth-devices-beneath-their-adapter-in-the-sidebar.md)

### Features that Require Human Input

Features asked for that can't be planned until the user answers a
question about them. Each bullet says what was asked and what's still to
decide; once it's settled, it moves to *Features' design notes* with a
number.

- *Default: nothing is waiting for input.*

## Bugs' design notes

**Data:** [work-log.csv](work-log.csv), as for features.

Each bug's cause and fix design, which links its plan side. ✅ fixed, 💡 not yet.

- ✅ [Bug 1: Graphs stretch old points after a time range change](design/bugs/bug-01-graphs-stretch-old-points-after-a.md)
- ✅ [Bug 2: An APU's package power shown as the GPU's](design/bugs/bug-02-an-apu-s-package-power-shown.md)
- ✅ [Bug 3: An APU's graphics memory shown as the carve-out alone](design/bugs/bug-03-an-apu-s-graphics-memory-shown.md)
- ✅ [Bug 4: AMD processes' video memory counted twice](design/bugs/bug-04-amd-processes-video-memory-counted-twice.md)
- ✅ [Bug 5: The README installed an old version](design/bugs/bug-05-the-readme-installed-an-old-version.md)
- ✅ [Bug 6: An AMD GPU's fdinfo was read twice per update](design/bugs/bug-06-an-amd-gpu-s-fdinfo-was.md)
- ✅ [Bug 7: The collector's process name was cut short](design/bugs/bug-07-the-collector-s-process-name-was.md)
- ✅ [Bug 8: Lightweight Mode froze the window at start](design/bugs/bug-08-lightweight-mode-froze-the-window-at.md)
- ✅ [Bug 9: A window's graphs missed the collector's last seconds](design/bugs/bug-09-a-window-s-graphs-missed-the.md)
- ✅ [Bug 10: The Lightweight switch showed the setting, not the mode](design/bugs/bug-10-the-lightweight-switch-showed-the-setting.md)
- ✅ [Bug 11: Lightweight Mode's Processor and Memory pages were blank](design/bugs/bug-11-lightweight-mode-s-processor-and-memory.md)
- ✅ [Bug 12: A test started the installed collector](design/bugs/bug-12-a-test-started-the-installed-collector.md)
- ✅ [Bug 13: The Overview's tables changed width with their contents](design/bugs/bug-13-the-overview-s-tables-changed-width.md)
- ✅ [Bug 14: *Restart Now* renamed the window "python3"](design/bugs/bug-14-restart-now-renamed-the-window-python3.md)
- ✅ [Bug 15: A second recorder waits instead of leaving](design/bugs/bug-15-a-second-recorder-waits-instead-of.md)
- ✅ [Bug 16: A recorder stopped by a signal isn't started again](design/bugs/bug-16-a-recorder-stopped-by-a-signal.md)
- ✅ [Bug 17: Graphs from the history miss a point every few minutes](design/bugs/bug-17-graphs-from-the-history-miss-a.md)
- ✅ [Bug 18: A Time Range change shows the last seconds as "not running"](design/bugs/bug-18-a-time-range-change-shows-the.md)
- ✅ [Bug 19: An idle Intel GPU's Overview card is a blank chart](design/bugs/bug-19-an-idle-intel-gpu-s-overview.md)
- ✅ [Bug 20: A chart with no readings is drawn blank](design/bugs/bug-20-a-chart-with-no-readings-is.md)
- ✅ [Bug 21: An NVIDIA GPU too new for pci.ids is named "NVIDIA GPU"](design/bugs/bug-21-an-nvidia-gpu-too-new-for.md)
- ✅ [Bug 22: The window freezes after unlocking or waking from suspend](design/bugs/bug-22-the-window-freezes-after-unlocking-or.md)
- ✅ [Bug 23: Dialogs stack on every press](design/bugs/bug-23-preferences-and-other-dialogs-stack.md)
- ✅ [Bug 24: Memory grows each time Preferences opens](design/bugs/bug-24-memory-grows-each-time-preferences-opens.md)
- ✅ [Bug 25: A mismatched install starts with no window](design/bugs/bug-25-a-mismatched-install-starts-with-no-window.md)
- ✅ [Bug 26: About 1 MB still leaks when Preferences opens](design/bugs/bug-26-about-1-mb-still-leaks-when-preferences-opens.md)
- ✅ [Bug 27: Gtk-CRITICAL when a GPU Details view takes the focus](design/bugs/bug-27-gtk-critical-when-a-details-view-takes-focus.md)
- ✅ [Bug 28: Preferences still keeps 1–3 MiB of native memory per open](design/bugs/bug-28-preferences-still-keeps-native-memory.md)
- ✅ [Bug 29: Graphs go off screen when an info line wraps](design/bugs/bug-29-graphs-go-off-screen-when-an-info-line-wraps.md)
- ✅ [Bug 30: A Proccoli password prompt can run intel_gpu_top as root with any arguments](design/bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md)
- ✅ [Bug 31: One password lets Proccoli act on any process for minutes, by bare PID too](design/bugs/bug-31-one-password-acts-on-any-process-for-minutes.md)
- ✅ [Bug 32: A group member can exhaust or forge the machine recorder's GPU details](design/bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)
- ✅ [Bug 33: The Switch To extension shows every program the session's window titles](design/bugs/bug-33-the-switch-to-extension-shares-window-titles.md)
- ✅ [Bug 34: Other people's process names and devices' text are read as markup](design/bugs/bug-34-process-names-and-device-text-read-as-markup.md)
- ✅ [Bug 35: A collapsed group's chart shows only its first device](design/bugs/bug-35-a-collapsed-group-s-chart-shows-only-its-first-device.md)
- ✅ [Bug 36: The Overview's grid breaks with wider fonts](design/bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md)
- ✅ [Bug 37: Exports are readable by other users](design/bugs/bug-37-exports-are-readable-by-other-users.md)
- ✅ [Bug 38: `proccoli --system --status` reads your own history](design/bugs/bug-38-proccoli-system-status-reads-your-own-history.md)
- ✅ [Bug 39: Some palette colors are too close or too faint](design/bugs/bug-39-palette-colors-too-close-or-too-faint.md)
- ✅ [Bug 40: A few labels break the wording rules](design/bugs/bug-40-ui-wording-slips.md)
- ✅ [Bug 41: A graphs-fit test fails at random on CI](design/bugs/bug-41-a-graphs-fit-test-fails-at-random.md)
- ✅ [Bug 42: Eleven built Features are still open in the work log](design/bugs/bug-42-eleven-built-features-are-still-open-in-the.md)
- ✅ [Bug 43: An export's database copy is readable by other users](design/bugs/bug-43-an-exports-database-copy-is-readable-by-other.md)
- ✅ [Bug 44: A test run replaces the release's packages](design/bugs/bug-44-a-test-run-replaces-the-releases-packages.md)
- ✅ [Bug 45: proccoli --url prints an address that doesn't open](design/bugs/bug-45-proccoli-url-prints-an-address-that-doesnt-open.md)
- ✅ [Bug 46: The user guide's README link goes to GitHub](design/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md)
- ✅ [Bug 47: The Bluetooth entry and Overview card chart nothing](design/bugs/bug-47-the-bluetooth-entry-and-overview-card-chart-nothing.md)

### Bugs that Require Human Input

Bugs reported that can't be fixed until the user answers a question
about them (is it a bug, which behavior is right). Once it's settled, it
moves to *Bugs' design notes* with a number.

- *Default: nothing is waiting for input.*

## Spikes' notes

**Data:** [work-log.csv](work-log.csv), as for features.

Each spike's notes (sources, findings, options, answer), which link its plan side. ✅ answered, 🚧 in progress, 💡 not yet, ✖ dropped.

- ✅ [Spike 1: Security: root, sudo and privilege escalation](design/spikes/spike-01-security-root-sudo-and-privilege-escalation.md)
- ✅ [Spike 2: Security: a second review, beyond root](design/spikes/spike-02-security-a-second-review-beyond-root.md)
- ✅ [Spike 4: What's unfinished, and what the docs lack, before 1.0.0](design/spikes/spike-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md)
- ✅ [Spike 5: Standards audit](design/spikes/spike-05-standards-audit.md)
- ✅ [Spike 6: Security review](design/spikes/spike-06-security-review.md)
- ✅ [Spike 7: Standards audit](design/spikes/spike-07-standards-audit.md)
- ✅ [Spike 8: Standards audit](design/spikes/spike-08-standards-audit.md)
- ✅ [Spike 9: Licensing check](design/spikes/spike-09-licensing-check.md)
- ✅ [Spike 10: Standards audit](design/spikes/spike-10-standards-audit.md)
- ✅ [Spike 11: Bluetooth monitoring and metrics](design/spikes/spike-11-bluetooth-monitoring-and-metrics.md)
- ✅ [Spike 12: Refactoring audit](design/spikes/spike-12-refactoring-audit.md)
- ✅ [Spike 13: Standards audit](design/spikes/spike-13-standards-audit.md)
- ✅ [Spike 14: Licensing check](design/spikes/spike-14-licensing-check.md)
- ✅ [Spike 15: Standards audit](design/spikes/spike-15-standards-audit.md)
- ✅ [Spike 16: Licensing check](design/spikes/spike-16-licensing-check.md)
- ✅ [Spike 17: Standards audit](design/spikes/spike-17-standards-audit.md)
- ✅ [Spike 18: Licensing check](design/spikes/spike-18-licensing-check.md)

### Spikes that Require Human Input

Questions to look into that can't start until the user says what they
want answered. Once it's settled, it moves to *Spikes' notes*
with a number.

- *Default: nothing is waiting for input.*

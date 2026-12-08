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

Released Features, Bugs and Spikes are listed by release in [DONE.md](design/DONE.md).

- 💡 [Feature 17: The Web GUI for machines on the local network (brainstorm)](design/features/feature-17-the-web-gui-for-machines-on.md)
- ✖ [Feature 69: A shared app library: mamadingleberry-app (cancelled: moved to mamadingleberry-app)](design/features/feature-69-a-shared-app-library.md)
- ✅ [Feature 43: A versioned readings protocol](design/features/feature-43-a-versioned-readings-protocol.md)
- ✅ [Feature 44: One recorder client for every reader](design/features/feature-44-one-recorder-client-for-every-reader.md)
- 💡 [Feature 45: A package per program](design/features/feature-45-a-package-per-program.md)
- 💡 [Feature 46: Display-free views shared by every front end](design/features/feature-46-display-free-views-shared-by-every-front-end.md)
- 💡 [Feature 47: History reading and writing apart](design/features/feature-47-history-reading-and-writing-apart.md)
- 💡 [Feature 48: The window reads only from a recorder](design/features/feature-48-the-window-reads-only-from-a-recorder.md)
- ✖ [Feature 49: Stable device identity (cancelled: replaced by Features 87 and 88)](design/features/feature-49-stable-device-identity.md)
- 💡 [Feature 50: ARM and other non-PCI hardware](design/features/feature-50-arm-and-other-non-pci-hardware.md)
- 💡 [Feature 51: Layered settings for every program](design/features/feature-51-layered-settings-for-every-program.md)
- 💡 [Feature 52: One process sampler for every front end](design/features/feature-52-one-process-sampler-for-every-front-end.md)
- 💡 [Feature 53: A history per machine, with schema migrations](design/features/feature-53-a-history-per-machine-with-schema-migrations.md)
- 💡 [Feature 71: The user guide to the new guide and screenshot standards](design/features/feature-71-the-user-guide-to-the-new-guide-and.md)
- 💡 [Feature 73: Datadog-like monitoring in the Web GUI](design/features/feature-73-datadog-like-monitoring-in-the-web-gui.md)
- 💡 [Feature 78: Smaller test modules with shared UI test setup](design/features/feature-78-smaller-test-modules-with-shared-ui-test-setup.md)
- 💡 [Feature 79: Oversized source modules and functions split](design/features/feature-79-oversized-source-modules-and-functions-split.md)
- 🚧 [Feature 81: The mamadingleberry-app library as a dependency](design/features/feature-81-the-mamadingleberry-app-library-as-a-dependency.md)
- ✅ [Feature 82: The basic modules and logging from the shared library](design/features/feature-82-the-basic-modules-and-logging-from-the-shared.md)
- ✅ [Feature 83: Colors, styles and settings from the shared library](design/features/feature-83-colors-styles-and-settings-from-the-shared-library.md)
- ✅ [Feature 84: Charts, rows, ranges and the toolbar from the shared library](design/features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md)
- 💡 [Feature 85: Previously seen Bluetooth devices and their history](design/features/feature-85-previously-seen-bluetooth-devices-and-their-history.md)
- 💡 [Feature 86: None, one and several of each part in the demo and tests](design/features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md)
- 💡 [Feature 87: Part identity for each kind](design/features/feature-87-part-identity-for-each-kind.md)
- 💡 [Feature 88: Parts and roles in the history](design/features/feature-88-parts-and-roles-in-the-history.md)
- 💡 [Feature 89: Past parts and swaps in the window](design/features/feature-89-past-parts-and-swaps-in-the-window.md)
- ✅ [Feature 90: The sidebar meter from the app library](design/features/feature-90-the-sidebar-meter-from-the-app-library.md)

### Features that Require Human Input

Features asked for that can't be planned until the user answers a
question about them. Each bullet says what was asked and what's still to
decide; once it's settled, it moves to *Features' design notes* with a
number.

- *Default: nothing is waiting for input.*

## Bugs' design notes

**Data:** [work-log.csv](work-log.csv), as for features.

Each bug's cause and fix design, which links its plan side. ✅ fixed, 💡 not yet.

- ✅ [Bug 48: Another user can reuse the browser view's sign-in](design/bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md)
- ✅ [Bug 49: Refused requests keep the browser view from going idle](design/bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md)
- ✅ [Bug 50: A screenshot run sometimes loses a scene](design/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md)
- ✅ [Bug 51: People outside the proccoli group lose their recorder](design/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md)
- 💡 [Bug 52: The browser view's picture can't start Firefox](design/bugs/bug-52-the-browser-views-picture-cant-start-firefox.md)

### Bugs that Require Human Input

Bugs reported that can't be fixed until the user answers a question
about them (is it a bug, which behavior is right). Once it's settled, it
moves to *Bugs' design notes* with a number.

- *Default: nothing is waiting for input.*

## Spikes' notes

**Data:** [work-log.csv](work-log.csv), as for features.

Each spike's notes (sources, findings, options, answer), which link its plan side. ✅ answered, 🚧 in progress, 💡 not yet, ✖ dropped.

- ✅ [Spike 19: Standards audit](design/spikes/spike-19-standards-audit.md)
- ✅ [Spike 20: Security review](design/spikes/spike-20-security-review.md)
- ✅ [Spike 21: Refactoring audit](design/spikes/spike-21-refactoring-audit.md)
- 💡 [Spike 22: A battery full below 100%](design/spikes/spike-22-a-battery-full-below-100.md)
- ✅ [Spike 23: Standards audit](design/spikes/spike-23-standards-audit.md)
- 💡 [Spike 24: Ctrl+Q doesn't always quit](design/spikes/spike-24-ctrl-q-doesnt-always-quit.md)
- ✅ [Spike 25: Every component can be swapped over time](design/spikes/spike-25-every-component-can-be-swapped-over-time.md)
- ✅ [Spike 26: Standards audit](design/spikes/spike-26-standards-audit.md)

### Spikes that Require Human Input

Questions to look into that can't start until the user says what they
want answered. Once it's settled, it moves to *Spikes' notes*
with a number.

- *Default: nothing is waiting for input.*

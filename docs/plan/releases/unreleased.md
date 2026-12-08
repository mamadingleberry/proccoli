# Unreleased

*Not released yet.* Work done since v1.7.1; it becomes the next release.

## Features

- [Feature 82: The basic modules and logging from the shared library](../features/feature-82-the-basic-modules-and-logging-from-the-shared.md): Proccoli's basic modules and its logging come from the shared `mamadingleberry-app` library. Users notice one thing: a sensor that reports an error shows no reading, where it showed "nan".
- [Feature 83: Colors, styles and settings from the shared library](../features/feature-83-colors-styles-and-settings-from-the-shared-library.md): Proccoli's colors, styles, theme and settings come from the same library. Nothing you see changes, and your settings are kept.
- [Feature 84: Charts, rows, ranges and the toolbar from the shared library](../features/feature-84-charts-rows-ranges-and-the-toolbar-from-the-shared.md): Proccoli's charts, rows, time ranges, graph toolbar and the pages it builds when you open them come from the same library. Nothing you see changes.
- [Feature 43: A versioned readings protocol](../features/feature-43-a-versioned-readings-protocol.md) (F43.5): the recorder speaks only the documented protocol. Install `proccoli` and `proccoli-gui` from the same release: a window, `--watch` or browser view can't read a recorder from before v1.4.0, and says to update Proccoli.
- [Feature 44: One recorder client for every reader](../features/feature-44-one-recorder-client-for-every-reader.md) (F44.5): the window, `proccoli --watch` and the browser view follow the same recorder. On a machine that records for everyone, members of the `proccoli` group see the machine's readings and history in each, and `--watch` no longer stops with *no answer* for people outside the group.
- [Feature 90: The sidebar meter from the app library](../features/feature-90-the-sidebar-meter-from-the-app-library.md): the sidebar's bars and charts come from the shared library; Proccoli now needs mamadingleberry-app 0.6.0 or later.

## Spikes

- [Spike 19: Standards audit](../spikes/spike-19-standards-audit.md): nothing to fix.
- [Spike 20: Security review](../spikes/spike-20-security-review.md): Bugs 48–49.
- [Spike 21: Refactoring audit](../spikes/spike-21-refactoring-audit.md): light refactoring only.
- [Spike 23: Standards audit](../spikes/spike-23-standards-audit.md): two stale test-file names, fixed.
- [Spike 25: Every component can be swapped over time](../spikes/spike-25-every-component-can-be-swapped-over-time.md): Features 86–89.
- [Spike 26: Standards audit](../spikes/spike-26-standards-audit.md): four doc slips, fixed.

## Bugs

- [Bug 48: Another user can reuse the browser view's sign-in](../bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md): an address from *Open in Browser* or `proccoli --url` signs in once, and a page's sign-in lasts 12 hours or until the browser view stops.
- [Bug 49: Refused requests keep the browser view from going idle](../bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md)
- [Bug 50: A screenshot run sometimes loses a scene](../bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md): `make screenshots` saves every scene, even on a busy machine, and says why when it can't.
- [Bug 51: People outside the proccoli group lose their recorder](../bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md): on a machine that records for everyone, people outside the `proccoli` group keep their own recorder and history, as the guide says, instead of losing both.

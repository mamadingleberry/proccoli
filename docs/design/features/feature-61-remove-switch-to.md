# Feature 61: Remove Switch To

Plan: [plan/features/feature-61-remove-switch-to.md](../../plan/features/feature-61-remove-switch-to.md)

*✅ Built; in v1.0.0.*

### Context

*Switch To* ([Feature 5](feature-05-switch-to-any-running-app.md)) needed
a GNOME Shell extension to reach most apps on Wayland, a Preferences group
to install it, and a log-in to start it; it was the one part of Proccoli
running inside the Shell, and the source of [Bug 33](../bugs/bug-33-the-switch-to-extension-shares-window-titles.md).

### Decision

Removed for 1.0.0 (the user's call). What stays is only the clean-up: an
installed package's copy goes with the package (dpkg removes files it no
longer ships); a copy a source run put in the person's own folder is
uninstalled by the window at start, through GNOME Shell (which also drops
it from the enabled list).

### Trade-offs

No way to bring another app's window forward from Proccoli; GNOME's own
overview does that.

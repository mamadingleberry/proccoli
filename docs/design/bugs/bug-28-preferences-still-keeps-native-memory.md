# Bug 28: Preferences still keeps 1–3 MiB of native memory per open

Plan: [plan/bugs/bug-28-preferences-still-keeps-native-memory.md](../../plan/bugs/bug-28-preferences-still-keeps-native-memory.md)

*Fixed: not a leak.* Over 120 opens, memory levels off (+0.01 MiB per
open over the last 24). GTK and libadwaita fill caches over the first
few dozen opens and then stop; the 30-open average made that look like
a leak. `tests/ui/dialog_memory.py` now prints the memory along the way
and the last stretch's rate. The options below were weighed before the
measurements; none was needed, and Option A, tried, levelled off at the
same place.

## Where the memory goes

Proccoli lets go of everything it owns when Preferences closes
([Bug 24](bug-24-memory-grows-each-time-preferences-opens.md) and
[Bug 26](bug-26-about-1-mb-still-leaks-when-preferences-opens.md)), and
the Python heap stays flat, so the growth is native. The likely places,
which the plan's steps tell apart:

- **libadwaita** keeps state for each dialog it builds. Bug 26 measured
  about 1.7 MiB for each `Adw.AboutDialog` on libadwaita 1.5.
- **GTK's renderer** (`ngl` or `vulkan`) caches glyph atlases and
  textures for every new widget tree. This should level off; a real leak
  won't.
- **GObject type or class data**, or a closure kept by a toplevel
  signal, which `heaptrack` would show.

```mermaid
flowchart TD
    O["Preferences opened and closed"] --> P{"Proccoli objects freed?"}
    P -->|"yes (measured)"| H{"Python heap grows?"}
    H -->|"no (measured)"| N["native memory"]
    N --> A{"bare Adw.PreferencesDialog grows too?"}
    A -->|yes| L["in libadwaita"]
    A -->|no| R{"does it change with GSK_RENDERER?"}
    R -->|yes| G["in GTK's renderer caches"]
    R -->|no| T["heaptrack: who holds it"]
```

## Options for the fix

**Option A: build Preferences once and show it again** (as About already
does). This stops the growth whatever the library's cause is. Preferences
would have to reset when it's shown again: the first page, the search
cleared, the entry pages dropped, and its rows matching the current
settings, which they already follow through their handlers. It costs
about the dialog's memory while the app runs, roughly what a single open
costs now. This is the smallest change and works on the platform floor.

**Option B: a plain `Gtk.Window` instead of `Adw.PreferencesDialog`.**
This only helps if B28.1 shows `Adw.Dialog` is the cause. Preferences
would lose the adaptive sheet on narrow windows and libadwaita's look,
unless it rebuilt them itself.

**Option C: change the toolkit.** If GTK or libadwaita itself is the
cause, other toolkits avoid it:

| Choice | What changes | Weighed against Proccoli's [technology decisions](../03-technology-decisions.md) |
|---|---|---|
| GTK 4 without libadwaita | Plain GTK widgets and our own CSS | Loses the GNOME look, the adaptive layouts and `Adw.StyleManager`; doesn't help if the cause is in GTK |
| Qt 6 (PySide6) | A rewrite of every widget | Not a system package on Ubuntu 24.04 in the same way; looks out of place on GNOME; months of work |
| Web UI only (Feature 16) | The browser does the drawing | Feature 16 is already planned as an addition, not a replacement for the window |
| Separate process for Preferences | All its memory goes back to the OS when it exits | Settings already go through GSettings, so a second process can change them; it costs startup time and a second window to manage |

**Recommendation (before the measurements):** finish the measurements first. If the cause is in
libadwaita or GTK, take Option A, and report the leak upstream with
B28.1's probe. Changing the toolkit (Option C) would replace the whole UI
layer to save 1–3 MiB per open of one dialog, and Option A fixes that
already; it belongs in the [open decisions](../12-open-decisions.md)
only if more leaks like this turn up. A separate process for Preferences
is the only Option C row that keeps the toolkit, and it's the fallback if
Option A's reset turns out fragile.

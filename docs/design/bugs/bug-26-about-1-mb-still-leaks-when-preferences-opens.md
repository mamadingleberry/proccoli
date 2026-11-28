# Bug 26: About 1 MB still leaks when Preferences opens

Plan: [plan/bugs/bug-26-about-1-mb-still-leaks-when-preferences-opens.md](../../plan/bugs/bug-26-about-1-mb-still-leaks-when-preferences-opens.md)

*Fixed.* Three things outlived the dialog that showed them. The rule from
[Bug 24](bug-24-memory-grows-each-time-preferences-opens.md) applies to
each part of a dialog, not just the dialog itself: whatever hands GTK a
callback that refers back to it must take that callback back when it's
done.

- **Entry pages.** Only one sidebar entry's page shows at a time, so
  `open_entry` lets go of every page opened before it
  (`_let_go_of_entry_pages`: `shutdown()`, which disconnects its settings
  handlers, then drops it). `closed` does the same.
- **`RangeEditor.release()`.** The editor's own handlers go through a
  `Connections`. Whoever owns the editor releases it when its dialog is
  done: Preferences on `closed`, and the toolbar's *Custom…* alert on its
  `response`, which also disconnects its own handler.
- **About is built once.** libadwaita 1.5 keeps about 1.7 MiB of every
  `Adw.AboutDialog` it builds, even after freeing it. That's outside
  Proccoli, so `Application` keeps one About dialog and shows it again;
  it never changes while the app runs.

```mermaid
flowchart LR
    O["open_entry(id)"] -->|"shutdown() + drop"| P["entry pages opened before"]
    C["Preferences closed"] --> P
    C -->|"release()"| R["RangeEditor"]
    T["Custom… answered"] -->|"release(), disconnect"| R2["its RangeEditor and alert"]
    A["show_about()"] -->|"the same dialog"| AD["one Adw.AboutDialog"]
```

`tests/ui/dialog_memory.py` checks this on a real display: it walks every
entry page and counts Proccoli's own live widgets as well as dialogs and
settings handlers.

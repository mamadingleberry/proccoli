# Bug 34: Other people's process names and devices' text are read as markup

Plan: [plan/bugs/bug-34-process-names-and-device-text-read-as-markup.md](../../plan/bugs/bug-34-process-names-and-device-text-read-as-markup.md)

*Fixed in v0.10.0.*

**Cause:** text from outside Proccoli given to libadwaita properties that
are Pango markup: formatting, and clickable `<a href>` links, came
through as written.

**Fix:** `ui/markup.py`'s `plain()` escapes; rows take `use_markup=False`
(libadwaita 1.2+). `tests/test_static.py`'s `MarkupTest` keeps it so:
dynamic `title=`, `subtitle=` and `description=` on `ActionRow`,
`SwitchRow`, `ExpanderRow`, `ComboRow`, `SpinRow`, `EntryRow`,
`PreferencesGroup` and `StatusPage` must be `plain()`ed or on a row with
markup off. Toasts already escaped their text, `InfoRow` its values.

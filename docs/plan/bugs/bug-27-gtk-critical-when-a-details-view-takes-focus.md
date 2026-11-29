# Bug 27: Gtk-CRITICAL when a GPU Details view takes the focus

Design note: [design/bugs/bug-27-gtk-critical-when-a-details-view-takes-focus.md](../../design/bugs/bug-27-gtk-critical-when-a-details-view-takes-focus.md)

*Fixed in v0.9.0.*

**Seen:** five `Gtk-CRITICAL: gtk_list_box_row_grab_focus: assertion
'box != NULL' failed` during `make screenshots`; the user asked to
address them.

**Cause:** with criticals made fatal (`G_DEBUG=fatal-criticals`) the
`narrow-gpu-details` scene stopped in `DetailHost.set_view`, when a GPU
Details source restarted and its tab switched views. A walk of the window
at that moment found `LegendChart` rows (list rows, `Adw.PreferencesRow`)
inside the Details chart grid's plain cards. When a new view takes the
focus, GTK offers it to each child in turn; `GtkListBoxRow`'s handler
assumes a list around the row and logs the critical. It happened on AMD
and Intel Details alike, depending on timing; it was harmless but noisy.

| Step | Done | Test |
|---|---|---|
| B27.1 | `graph_box.GraphRow`: the page graphs' row class (`GraphBox`, `LegendChart`, `DoubleGraphBox`) declines focus outside a list, as an unfocusable widget does; inside one, unchanged | `GraphRowsOutsideAListTest` (failed before: the critical logged); every GPU scene with `G_DEBUG=fatal-criticals`; the whole suite with criticals fatal |

**Cost:** 8.9 min; 25 model calls; 17,403 output tokens, 25,168 new input tokens, 11,576,054 cached input tokens re-read; ~$2.86 at API prices.

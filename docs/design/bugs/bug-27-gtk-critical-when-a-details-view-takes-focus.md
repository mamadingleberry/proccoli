# Bug 27: Gtk-CRITICAL when a GPU Details view takes the focus

Plan: [plan/bugs/bug-27-gtk-critical-when-a-details-view-takes-focus.md](../../plan/bugs/bug-27-gtk-critical-when-a-details-view-takes-focus.md)

*Fixed.* The page graphs are list rows so a device page's preferences
group can hold them; the GPU Details chart grid reuses them in plain
cards. `GraphRow.do_grab_focus` declines when the row's parent isn't a
`Gtk.ListBox`, so GTK's focus hand-off moves on instead of reaching
`GtkListBoxRow`'s list-only handler. Keyboard focus still reaches the
legend's buttons with Tab.

```mermaid
flowchart LR
    S["DetailHost.set_view: a new view"] --> F["GTK offers focus to each child"]
    F --> R{"GraphRow: parent a ListBox?"}
    R -- yes --> L["GtkListBoxRow's own focus"]
    R -- no --> N["decline: focus moves on (no critical)"]
```

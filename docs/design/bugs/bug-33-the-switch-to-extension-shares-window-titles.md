# Bug 33: The Switch To extension shows every program the session's window titles

Plan: [plan/bugs/bug-33-the-switch-to-extension-shares-window-titles.md](../../plan/bugs/bug-33-the-switch-to-extension-shares-window-titles.md)

*Fixed in v0.10.0.*

*The extension was later removed with Switch To ([Feature 61](../features/feature-61-remove-switch-to.md)).*

**Cause:** `Gio.DBusExportedObject.wrapJSObject` methods `List` and
`Activate`, reachable by every program on the session bus, and `List`
returned `win.get_title()`.

**Fix:** the methods are `ListAsync` and `ActivateAsync`, which first ask
the bus daemon who owns `APP_ID` (the window's `Gtk.Application` name, on
the same connection `System` calls from) and answer only that caller.
Titles are never returned (the signature keeps its string, empty, so an
older Proccoli still parses it). `WindowSwitcher.refresh_user_copy`
replaces an older user copy at the window's start; the Shell loads the
new one at the next log-in.

**Trade-off:** a program could own Proccoli's app name while Proccoli
isn't running, and then use the extension; it gets IDs, processes and app
IDs (no titles), and can raise windows. A stronger check would need the
caller's executable, which the Shell can't verify reliably.

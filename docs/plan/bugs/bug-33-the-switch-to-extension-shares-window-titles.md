# Bug 33: The Switch To extension shows every program the session's window titles

Design note: [design/bugs/bug-33-the-switch-to-extension-shares-window-titles.md](../../design/bugs/bug-33-the-switch-to-extension-shares-window-titles.md)

*Fixed in v0.10.0.*

*The extension was later removed with Switch To ([Feature 61](../features/feature-61-remove-switch-to.md)).*

**Seen:** [Investigation 2](../investigations/investigation-02-security-a-second-review-beyond-root.md), finding N1. The user: "do the medium and low hardening items".

**Cause:** the *Switch To* GNOME Shell extension exported `List` (every
window's ID, process, app and **title**) and `Activate` on the session
bus with no check of the caller. GNOME keeps window titles from
applications on purpose; any program in the session could read them, or
raise any window, while the extension was on.

## Steps

| Step | Do | Test |
|---|---|---|
| B33.1 | `List` returns an empty title for every window; Proccoli matches windows by process and app, never by title | `test_only_proccoli_and_no_titles` (`tests/test_windows.py`) failed before, passes after |
| B33.2 | `ListAsync` and `ActivateAsync` answer only the owner of Proccoli's app bus name (the window), asked of the bus daemon; anyone else gets `AccessDenied` | the same test; `test_javascript_parses` (`gjs`) |
| B33.3 | Version 2; an older copy in the person's own extensions folder (which overrides the system's) is replaced at start, from the checkout, or removed for an installed Proccoli's | `ExtensionUpdateTest` |

**Cost:** Bugs 33–34 and Feature 58, done together: 11.6 min; 54 model calls; 47,951 output tokens, 60,125 new input tokens, 37,628,538 cached input tokens re-read; ~$8.97 at API prices (all three).

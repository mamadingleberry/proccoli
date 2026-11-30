# Feature 61: Remove Switch To

Design note: [design/features/feature-61-remove-switch-to.md](../../design/features/feature-61-remove-switch-to.md)

*✅ Built; in v1.0.0.*

**Asked for (2026-11-29), toward 1.0.0:** "Remove the \"Switch to Window\"
feature for any of the Apps/Processes".

**Goal:** no *Switch To* in Apps or Processes, and nothing left of it:
its GNOME Shell extension, its Preferences group, its code.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F61.1 | Apps: the *Switch To* item and action gone, and the table's extra-item hooks with it | `test_an_apps_menu_has_no_switch_to` (`tests/test_ui_tables.py`) |
| F61.2 | `core/windows.py`, `System`'s window and extension calls, `NEW_WINDOW_ON_ACTIVATE`, `activation_token`, `AppContext.windows` removed; `data/gnome-shell/` and its install removed (`install.sh` removes an older install's copy) | `make check`; `tests/test_windows.py` removed with what it tested |
| F61.3 | Preferences → System loses *Window Switching* | `test_no_window_switching` (`tests/test_ui_dialogs.py`) |
| F61.4 | At start the window uninstalls the extension from the person's own folder (`OldExtension.remove_user_extension`: GNOME Shell's `UninstallExtension`, else removing the folder) | `OldExtensionTest` (`tests/test_system.py`) |
| F61.5 | The user guide, design §8, notes on Feature 5 and Bug 33 | `tests/test_docs.py` |

**Cost:** Features 61–62 and Investigation 4, done together: 13.9 min; 46 model calls; 39,155 output tokens, 75,654 new input tokens, 42,093,273 cached input tokens re-read; ~$9.81 at API prices (all three).

## Found after the release

- The extension's `extension.js` was the repository's only JavaScript, so
  GitHub's CodeQL default setup (which still listed JavaScript/TypeScript)
  failed on the 1.0.0 push: "CodeQL did not detect any code written in
  languages supported". The Python analysis passed. Fixed in the
  repository's settings (2026-11-30): code scanning now analyses Python
  only (`gh api -X PATCH repos/mamadingleberry/proccoli/code-scanning/default-setup -f 'languages[]=python'`).

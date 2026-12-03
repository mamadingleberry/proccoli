# Spike 24: Ctrl+Q doesn't always quit

Design note: [design/spikes/spike-24-ctrl-q-doesnt-always-quit.md](../../design/spikes/spike-24-ctrl-q-doesnt-always-quit.md)

*💡 Not started.*

**Question (2026-12-03):** the user finds that Ctrl+Q sometimes doesn't close Proccoli. When doesn't it, and why?

**Unblocks:** a Bug for each cause found.

## Steps

| Step | Look at | How |
|---|---|---|
| I24.1 | When it fails: which page, dialog or field has the focus (a search field, Preferences, About, a menu or popover, the process options), the window hidden or in Lightweight Mode, `--demo` | Try each on a real display; note what happens (nothing, the window closes but the process stays, a delay) |
| I24.2 | How the shortcut reaches the app: `set_accels_for_action("app.quit", ...)` in `app.py`, the shortcut tables in `ui/shortcuts.py`, and widgets or key controllers that take Ctrl+Q first | Read the code; GTK 4's shortcut and accelerator order |
| I24.3 | What quitting waits for: `Application.do_shutdown()`, the recorder client, timers and threads, a `hold()` left over | Read the code; time a quit with the log |
| I24.4 | The causes, each with a test that fails now | The design note's *Answer*, with a Bug per cause for the user |

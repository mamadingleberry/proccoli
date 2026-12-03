# Spike 24: Ctrl+Q doesn't always quit

Plan: [plan/spikes/spike-24-ctrl-q-doesnt-always-quit.md](../../plan/spikes/spike-24-ctrl-q-doesnt-always-quit.md)

*💡 Not started.*

## Looked at

- *Default: nothing yet.*

## Findings

How it's wired now: `ui/shortcuts.py` maps `app.quit` to `<Control>q`,
and `Application` (`app.py`) installs it with
`set_accels_for_action()`; the action calls `self.quit()`. An
application accelerator works in every window of the app, so a failure
points at something taking the key first (a focused widget, a dialog or
popover) or at a quit that starts but doesn't finish
(`do_shutdown()`). Not yet reproduced.

## Options

- *Default: none yet.*

## Answer

- *Default: not answered.*

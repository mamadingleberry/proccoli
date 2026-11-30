# Feature 74: Lightweight Mode shows only Overview, Apps and Processes

Design note: [design/features/feature-74-lightweight-mode-shows-only-overview-apps-and-processes.md](../../design/features/feature-74-lightweight-mode-shows-only-overview-apps-and-processes.md)

*✅ Built; in Unreleased.*

**Asked for (2026-11-30):** "i need a new feature logged for making lightweight mode only have Overview, Apps, and Processes panes"

**Goal:** in Lightweight Mode the window has three pages: *Overview*, *Apps* and *Processes*. The device pages (Processor, Memory, Drives, Network, graphics cards...) aren't in the sidebar and aren't built, so the mode uses less memory and is simpler to read. The Overview still shows every device's readings with its small chart.

**Decided (2026-11-30, with the user):**

- Clicking a device on the Overview does nothing in Lightweight Mode, with no hand cursor.
- The sidebar may use *Full* as well as *Icons Only* and *Hidden*; in Lightweight Mode its only graph is the progress bar.
- GPU details stay as they are (not started); a device page asked for on the command line or remembered opens the Overview (the recommended defaults, not raised separately).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F74.1 | The page list for Lightweight Mode: Overview, Apps, Processes only (display-free, beside `ui/navigation.py`) | Unit: Lightweight Mode's page list is exactly those three; the full window's is unchanged |
| F74.2 | The sidebar and the window build only those pages in Lightweight Mode; a device page asked for (a remembered last page, a click on the Overview, a command-line page) falls back to the Overview | UI smoke: no device page in the sidebar; a remembered device page opens the Overview |
| F74.2b | The sidebar in Lightweight Mode: *Full* allowed again; every entry's graph is a progress bar, whatever the entry's own choice (kept for the full window) | Unit on the display-free sidebar style; UI smoke with *Full* in Lightweight Mode |
| F74.3 | Preferences: settings that only affect device pages say so in Lightweight Mode (the padlock and its tooltip) | UI smoke on the Preferences notice |
| F74.4 | `tests/ui/shoot.py`'s Lightweight Mode scenes; the user guide's *Lightweight Mode* page (the *Pages* and *Device pages* rows, the device-page picture) | `make screenshots`; `tests/test_meta.py` |
| F74.5 | Design: `DESIGN_UML.md` and the Lightweight Mode section | `tests/test_docs.py` |

## Found while doing it

- The Overview's cards come from the sidebar's entries, so the device pages stay registered (as unbuilt stubs) with their rows hidden, rather than not being added.
- F74.3 needed no code: unpinning `sidebar-style` brought *Full* back to the menu and Preferences, and the new pins gray out *Graph Type* with its padlock.
- Overview, Apps and Processes have no sidebar meter, so with only those rows showing the progress-bar pin has nothing to draw today; it keeps any future meter cheap.
- The scenes `lightweight-processor` and `lightweight-gpu` became `lightweight-processes` (with the *Full* sidebar).
- `make screenshots` crashed in the headless display after two scenes (a segmentation fault in `win.present()`); the three Lightweight scenes were shot on their own and passed.
- The regression tests for lazily built pages (`test_ui_lightweight`, `test_ui_remote`) now use Lightweight Mode with every page openable, since the mode itself no longer opens device pages.

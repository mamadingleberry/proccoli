# Investigation 4: What's unfinished, and what the docs lack, before 1.0.0

Design note: [design/investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md](../../design/investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md)

*✅ Done.* The user chose the 1.0.0 scope; see *Answer* in the design note.

**Question (2026-11-29):** "I want to push for 1.0.0 release ... (3)
Identify any other unimplemented features that might have menus/etc in the
current code set (4) Analyze README.md and any other user guides for gaps
in screenshots, functionality, diagrams (e.g., perhaps a system level
diagram for proccoli and proccoli-gui, etc), and anything else". (Parts
(1) and (2) are Features 62 and 61.)

**Unblocks:** the scope of 1.0.0.

## Steps

| Step | Look at | How |
|---|---|---|
| I4.1 | Stubs and placeholders in the code | `grep` for not-implemented, TODO, stub, placeholder, "coming soon" |
| I4.2 | Every menu item in the window | Build the demo window, walk every menu, resolve each item's action |
| I4.3 | Open Features that touch something already on screen | `docs/PLAN.md`'s open Features against the menus |
| I4.4 | The README and the user guide: images, diagrams, the command-line options, the shortcuts, `SECURITY.md` | Read; `grep` each option and shortcut; list the screenshot scenes |

**Cost so far:** measured together with Features 61–62: 13.9 min; 46 model calls; 39,155 output tokens, 75,654 new input tokens, 42,093,273 cached input tokens re-read; ~$9.81 at API prices (all three).

# Feature 60: About Proccoli says what it does now

Design note: [design/features/feature-60-about-proccoli-says-what-it-does-now.md](../../design/features/feature-60-about-proccoli-says-what-it-does-now.md)

*✅ Built; in v1.0.0.*

**Asked for (2026-11-29):** "Update the About Proccoli since Details and
Acknowledgements have considerably increased in scope. Consider changing
\"The Proccoli contributors\" since it appears unused".

**Goal:** the About dialog describes Proccoli as it is now (the recorder,
the machine-wide recorder, three GPU vendors, the terminal view), credits
what it builds on, names who makes it, and helps people report problems.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F60.1 | `ui/about_text.py` (display-free): the description, links (user guide, releases, security policy), credits, acknowledgements; release notes from the metainfo file; the troubleshooting text | `tests/test_about.py`: release notes from markup, the shipped metainfo has this version's, the links' files exist, every chart palette is acknowledged, Claude credited |
| F60.2 | `about_dialog(debug_info, release_notes)`: developer `mamadingleberry` (was "The Proccoli contributors"), website, *Report an Issue*, *What's New*, *Troubleshooting*; `Application.build_about()` gathers versions, system, session, mode and recorder | `AboutDialogTest`: every part set; the troubleshooting text names no user, host or home folder |
| F60.3 | The metainfo's developer name; the user guide's *Reporting a problem*; screenshot scenes for the dialog's *Details* and *Acknowledgements* | `test_metainfo_validates`; `dialog-about`, `dialog-about-details`, `dialog-about-acknowledgements` looked at |

## Found while doing it

- "The Proccoli contributors" was also the copyright holder in `LICENSE`.
  That's a legal statement, so it's left for the user to decide; the
  About dialog and the metainfo now name the maintainer.
- `Adw.AboutDialog`'s rows push their pages through the
  `navigation.push` action, and their titles carry mnemonics (`_Details`):
  the screenshot script uses both to open a page.

**Cost:** 7.4 min; 26 model calls; 26,319 output tokens, 41,671 new input tokens, 22,260,221 cached input tokens re-read; ~$5.31 at API prices.

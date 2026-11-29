# Bug 34: Other people's process names and devices' text are read as markup

Design note: [design/bugs/bug-34-process-names-and-device-text-read-as-markup.md](../../design/bugs/bug-34-process-names-and-device-text-read-as-markup.md)

*Fixed in v0.10.0.*

**Seen:** [Investigation 2](../investigations/investigation-02-security-a-second-review-beyond-root.md), findings N2 and N3. The user: "do the medium and low hardening items".

**Cause:** libadwaita reads markup in a preferences group's title and
description, a row's title and subtitle, and a status page's description
(probed on libadwaita 1.5). *Process Options* titled its group with the
process's name (anyone's, any length when it comes from the command
line); Preferences showed devices' descriptions (a USB drive's own model)
in row subtitles; error pages showed exception and tool text.

## Steps

| Step | Do | Test |
|---|---|---|
| B34.1 | `ui/markup.py`: `plain()`; every dynamic text given to those widgets goes through it, and rows that show it set `use_markup=False` | `test_a_process_name_is_shown_as_it_is` (`tests/test_ui_dialogs.py`) failed before, passes after (and failed again with the fix reverted); the Preferences entry rows' `use_markup` |
| B34.2 | A static rule: in `ui/`, those widgets' `title`, `subtitle` and `description` are literals, `plain(...)`, or on a row with `use_markup=False` | `MarkupTest` (`tests/test_static.py`); it found 19 sites, all fixed |

**Cost:** Bugs 33–34 and Feature 58, done together: 11.6 min; 54 model calls; 47,951 output tokens, 60,125 new input tokens, 37,628,538 cached input tokens re-read; ~$8.97 at API prices (all three).

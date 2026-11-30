# Feature 63: The user docs for 1.0.0

Design note: [design/features/feature-63-the-user-docs-for-1-0-0.md](../../design/features/feature-63-the-user-docs-for-1-0-0.md)

*✅ Built; in v1.0.0.* Picked for 1.0.0 in [Investigation 4](../investigations/investigation-04-what-s-unfinished-and-what-the-docs-lack-before-1-0-0.md) (D1–D3, D6–D10).

**Goal:** the README, the user guide and `SECURITY.md` cover what a
1.0.0 user needs: how the parts fit, pictures of what they'll see, every
option, privacy, accessibility and graphics support; and a
`CONTRIBUTING.md` for contributors.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F63.1 | `SECURITY.md`: the supported series follows the version (0.10.x now); the removed extension gone; the machine recorder's D-Bus interface and files added | `test_the_security_policy_supports_this_release` (`tests/test_meta.py`) |
| F63.2 | README: *How it fits together* (a Mermaid diagram), sections and shaded gaps in *At a glance*, a link to `CONTRIBUTING.md` | `tests/test_meta.py` (links) |
| F63.3 | User guide: *How it fits together* (a labelled diagram), *Graphics support* (a table per vendor), *Accessibility*, *Privacy*; pictures of Preferences, an AMD *Details* tab, Lightweight Mode, a collapsed group, the export dialog, About's *Troubleshooting*, `--watch`'s Processes tab | `test_user_guide_links_resolve` |
| F63.4 | `make screenshots` keeps the guide's pictures too | – |
| F63.5 | `CONTRIBUTING.md`: the commands, where the docs are, the rules the tests check, Claude Code | `tests/test_meta.py` (links) |
| F63.6 | The release steps in the project's skill name `SECURITY.md` | – |

The *Command line* section came with [Feature 65](feature-65-man-pages.md).

## Found while doing it

- `SECURITY.md` still listed 0.4.x, and the GNOME Shell extension
  Feature 61 removed.
- The Accessibility section claims only what the code does: nothing in
  Proccoli reads GNOME's high-contrast setting, so it names Proccoli's
  own high-contrast styles; chart labels are sized in points through
  each widget's Pango context, so *Large Text* reaches them.
- The network check for *Privacy*: no module opens a connection.

**Cost:** 7.9 min; 40 model calls; 26,741 output tokens, 43,821 new input tokens, 11,659,978 cached input tokens re-read; ~$3.09 at API prices (includes preparing the 1.0.0 release).

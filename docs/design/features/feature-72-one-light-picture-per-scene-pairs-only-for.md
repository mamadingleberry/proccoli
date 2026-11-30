# Feature 72: One light picture per scene, pairs only for Appearance

Plan: [plan/features/feature-72-one-light-picture-per-scene-pairs-only-for.md](../../plan/features/feature-72-one-light-picture-per-scene-pairs-only-for.md)

*✅ Built; in Unreleased.*

### Context

Feature 67 shot every documentation scene in a light and a dark style
and showed each as a Light | Dark pair in the README and the guide. The
user found the pairs noise: two half-width pictures of the same thing
don't help a reader understand the app. The engineering skills decided
the same (their Feature 61: one style per scene, pairs only where the
look is the subject), but haven't built it yet. The pairs also doubled
`make screenshots` (136 scenes, about 25 minutes).

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (chosen)* | One light picture per scene, full width; only *Preferences › Appearance* (where you choose the style) keeps a pair; the four scenes the metainfo lists are also shot dark, for the app listing only | One picture per idea; about half the scenes; the file names and the 1.1.0 metainfo's links stay valid | Readers of the dark style see light pictures |
| 2 | Wait for the skills' Feature 61 in a plugin release | Done once, the plugin's way | The noise stays until then |
| 3 | Rename single pictures to `<scene>.png` (the skills' naming for one style) | Shorter names | Breaks the links in the installed 1.1.0 metainfo, which software centers fetch from `main` |

### Decision

**Chosen by the user (2026-11-30):** Proccoli now, ahead of the plugin;
light for the single pictures; pairs only for the Appearance preferences.
The kept file names and the app listing's dark pictures are this note's
call (option 3's cost).

### Design

`tests/ui/shoot.py`:

- `DOC_SCENES`: every documentation scene, shot as `<scene>-light`.
- `DOC_PAIRED`: the scenes also shot as `<scene>-dark` and shown as a
  pair (`preferences-appearance`).
- `STORE_SCENES`: the scenes the metainfo lists (`overview`,
  `gpu-intel-details`, `processes`, `no-data-striped`), also shot dark,
  for `<screenshot environment="gnome:dark">`; the README shows only
  their light picture.
- `tests/ui/terminal_shot.py`: each tab in a light terminal only.

`test_every_picture_comes_in_light_and_dark` becomes
`test_pictures_are_light_with_pairs_only_where_chosen` (`tests/test_meta.py`): a dark picture appears only in
a pair, on the same line as its light twin, and only for `DOC_PAIRED`;
every kept picture is used by the README, the guide or the metainfo,
and `docs/screenshots` holds nothing else.

### Trade-offs

- 136 window scenes become 59 (55 documentation scenes, Appearance's
  dark one, the four app-listing dark ones; the made-up test scenes
  stay).
- The high-contrast example shows the high-contrast light style only;
  *Accessibility* says the dark one exists.
- Stayed fixed: the palette (Okabe–Ito), demo data only, the names in
  `docs/screenshots/`, the metainfo's light and dark listing.

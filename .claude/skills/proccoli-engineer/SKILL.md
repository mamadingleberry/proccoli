---
name: proccoli-engineer
description: How to make any change in Proccoli (feature, bug fix, refactor, docs, release). Use before and while editing anything under src/, tests/, data/, packaging/ or docs/. Says where Proccoli's seams, tests, docs and version strings live, on top of the general software-project, software-design, software-testing, kind-desktop-app and kind-service skills.
---

# Engineering on Proccoli

**Mode:** full (2026-11-29: Proccoli is released and installed by others,
so the setup step's question doesn't apply).

**Depends on:** `software-project` (the `software-engineering` plugin,
`software-engineering:software-project`), which loads `software-design`,
`software-testing` and the kind skills (`kind-desktop-app`, `kind-service`:
`project_config.py skills` lists them); the plugin itself depends on
`engineering-skills`. Load `software-project` before anything else here.

**Load `software-project` first** (from the `software-engineering`
plugin, see `CLAUDE.md`); it brings in `software-design`,
`software-testing`, `kind-desktop-app` and `kind-service`. Those say *what* good
practice is. This skill says *where* it lives in Proccoli, and where
Proccoli is stricter. A change isn't finished until every section below
is done and the tests pass.

**Settings:** `docs/project-engineer.yml` holds Proccoli's answers to the
plugin's questions (mode, commands, platforms, git, forge, version files,
the AI statement, the privacy allow list); the plugin's scripts read it.
This skill says the same things in Proccoli's words and adds what the
file can't; where the two disagree, fix whichever is wrong in the same
change. **Design first** is on: `work_log.py` won't mark work started or
done before its design note exists.

**New features use the shared library.** Every new feature builds on
`mamadingleberry-app` (`../mamadingleberry-app`, imported as
`mamadingleberry_app`): its widgets, charts, rows, settings, colors,
dialogs, history and testing helpers, rather than new copies in Proccoli.
Before designing a feature, list what it needs and check each piece
against the library's modules and docs; the design note names the
library modules it uses. **If the library doesn't have something the
feature needs, stop and ask the user** with a selection prompt, before
writing that part: add it to the library first (recommended when other
apps could use it), build it in Proccoli for now (logged to move later),
or change the feature. Never quietly write a Proccoli-only version of
something that belongs in the library.

**A prototype** follows `software-prototype` instead, on a
`prototype/<name>` branch in `prototypes/<name>/`; `tests/test_static.py`
and the docs tests don't look there. Graduating it brings it under this
skill.

## 1. Design for testing: Proccoli's seams

- **The composition roots:** `context.build_context()` → `AppContext`
  (the window) and `build_metrics_context()` → `MetricsContext` (the
  recorder, `proccoli`). Services are created only there and take what
  they need as constructor arguments. No module-level state, singletons
  or globals.
- **OS access goes through the seams:**
  - every `/proc` and `/sys` read goes through `SysRoot`; tests use a
    fixture tree under `tests/fixtures/` (capture with
    `tests/fixtures/capture.sh`);
  - everything else (`os.kill`, `subprocess`, `shutil.which`, `pwd`,
    D-Bus, app launching...) goes through `System`, faked by `FakeSystem`
    in `tests/helpers.py`;
  - time and scheduling are injectable (`Ticker`, `clock=`, `sleep=`,
    `schedule=` like `StallWatchdog`);
  - settings come from `Settings`; tests use `Settings.for_tests()`;
  - the style manager, launchers and log files are injected
    (`Theme(settings, style_manager)`, `PreferencesDialog(launcher=...)`,
    `Application(log_file=...)`).
- **Logic out of widgets:** pure, display-free modules such as
  `ui/navigation.py`,
  `ui/sidebar_style.py`, `processes/top.py`.
- **Layers:** UI → Domain → Core, never back. Domain modules don't import
  Gtk at module level and report changes through GObject signals. The
  `proccoli` package (the recorder) never imports the GUI
  (`packaging/split.py` lists which files go where).
- **New GPU backends** live in their own `gpu/<vendor>/` package and need
  only a registration line outside it (the checklist in
  `docs/plan/archive/milestones/M16-*.md`).
- **Platform floor:** Ubuntu 24.04 (GTK 4.14, libadwaita 1.5, GLib 2.80).
  Newer APIs go through the library's `mamadingleberry_app.ui.compat` or a `hasattr` check.
- `tests/test_static.py` enforces much of this (OS calls, Gtk imports,
  docstrings, settings keys, icons, the install split, libadwaita
  versions, no planning references, even across a line break). Don't
  weaken it to make a change pass: fix the change.

## 2. Tests

- Unit tests use `tests/helpers.py` (`FakeRoot`, `FakeSystem`,
  `FakeStreamReader`, `FakeStyleManager`, `make_context`) and fixtures.
- UI code gets at least a smoke test on the headless Broadway display;
  plain `make test` skips those, `make ui-test` runs them.
- A new key in `data/io.github.mamadingleberry.Proccoli.gschema.xml`
  needs a settings test and must actually be used (the static test checks
  both ways).
- Visual changes: add or update a scene in `tests/ui/shoot.py`, run
  `make screenshots` and look at the scenes that changed (a scene that
  reports FAIL says why, such as nothing painted in 20 s; every scene is
  expected to pass, so look into one that doesn't).
- **Documentation pictures** (the README's and the user guide's) are
  `DOC_SCENES` in `tests/ui/shoot.py` (the terminal's in
  `tests/ui/terminal_shot.py`): one picture per scene, in the light
  style (`<scene>-light.png`), with a color-blind-safe palette
  (`DOC_PALETTE`, Okabe–Ito; the accessibility examples use the other
  four), from the demo's made-up computer. Only the scenes where the look
  is the subject (`DOC_PAIRED`: *Preferences › Appearance*) are also shot
  dark and shown as a Light | Dark pair; `STORE_SCENES` are also shot
  dark for the metainfo's app listing only. A user-visible feature gets
  its scene and one picture in the guide;
  `test_pictures_are_light_with_pairs_only_where_chosen`
  (`tests/test_meta.py`) checks the pairs, use and stale files.
- **The plugin's checks** run as tests (`tests/test_standards.py`:
  `check_release.py`, `check_readme.py`, `check_privacy.py`), and skip
  where the plugin isn't installed (the CI). Run `check_forge.py` when
  the forge settings change.
- While working, `make test` (no display, seconds); before finishing,
  `make check` (everything, on the headless display), and report the
  real results. Both print one line when all pass, and only the failures
  otherwise (`tools/software-engineering/run_quiet.py`, copied from the plugin by `vendor.py`); `make test-verbose` is for people.

## 3. Docs: PLAN.md, DESIGN.md, the user guide and README.md

Check all three every time. The two docs are indexes: read them, then
open only the files the change needs.

- **Features, bugs and releases:** documented and indexed only as
  `software-design` *Tracking work* says.
- Update the test counts in PLAN.md's *Current state*.
- **docs/DESIGN.md** and **docs/design/**: update the five overviews on
  its *Start here* line when what they show changes:
  `design/DESIGN_UML.md`, `DESIGN_DB.md`, `DESIGN_SYSTEM.md` (colors,
  palettes, styles, the logo, UI wording), `DESIGN_API.md` (both command
  lines, the D-Bus interface, the helper, the export files) and
  `DESIGN_SECURITY.md` (rights, trust boundaries, threats); the package layout (§4.1), `AppContext` and seams (§4.2),
  settings keys (§11), and any section whose behaviour changed. Mermaid
  diagrams stay in line with the code; note the Feature or Bug that
  introduced a behaviour there (never a milestone), never in the code.
- **Every request, the standing sections** (`software-design`'s rule;
  here): `design/01-goals-and-non-goals.md` (direction: the recorder and
  window split, pluggable GPU details, customisation, the Web UI and
  network monitoring to come), `design/03-technology-decisions.md`,
  `design/04-architecture-overview.md`, `design/10-runtime-flow.md`,
  `design/12-open-decisions.md`, and `design/02-prior-art.md` when
  Proccoli's differences from Resources change. Platforms (in
  `03-technology-decisions.md`, *Platforms*): x86_64; tested on Ubuntu
  24.04, expected to work on Debian 13 and any recent Linux with the
  libraries.
- `tests/test_docs.py` checks that links resolve, every file is reachable
  from its index, each index stays under 32 KB, and `DESIGN_DB.md` names
  every table the code creates.
- **README.md** is the short page (the layout in `software-project`'s
  README template; `check_readme.py` checks the order): what Proccoli
  is, the AI statement as a blockquote, requirements (with the
  architectures), install, common tasks with screenshots, privacy, help,
  *Not affiliated*, license. The AI statement (`ai_disclosure.text`) is
  word for word in the README, at the top of the guide and in
  `ui/about_text.py` (`AI_DISCLOSURE`). The README is also installed
  with the guide and shown offline by *Help* (`/guide/readme`), so its
  links into `docs/` and its pictures must be the guide's own
  (`docs/user-guide/…`, `docs/screenshots/…`), and anything else is
  expected online; `tests/test_guide.py` renders it. A standards audit
  checks README changes against this. **docs/USER-GUIDE.md** is the user guide's index; its topic
  pages are in `docs/user-guide/` (getting started, the window, devices,
  apps and processes, charts and history, preferences, Lightweight Mode,
  the terminal, accessibility, files and privacy, troubleshooting): what
  users see and do. A user-visible change goes in its topic page (a new
  topic gets a page and a line in the index), and in the README only if
  it changes one of its tasks. Neither has milestones, class names or
  design references. `make screenshots` refreshes every documentation
  picture from the demo.
- Write as `VOICE.md` says, for the readers in `AUDIENCE.md`. Spell it
  "color" (American) in code, UI text and docs alike.

## 4. Light refactoring

As `software-design` says. Anything bigger (moving modules, changing
interfaces across layers) gets its own feature file, like
`docs/plan/features/feature-21-*.md`.

## 5. Releases: where the version lives

**Offer a release; never cut one unasked.** Whenever
`docs/plan/releases/unreleased.md` lists any Feature or Bug, the
response's **Next** offers a release in a selection prompt: the version
it would be (a Feature: minor; only Bugs: patch), and whether waiting is
better (for example, nothing in the installed app changed).

Follow `software-project`'s release steps. The version is written in:

- `src/proccoli/__init__.py` (`__version__`; `packaging/build-deb.sh`
  reads it);
- `data/io.github.mamadingleberry.Proccoli.metainfo.xml` (a new
  `<release>` with the description);
- `README.md` and `docs/USER-GUIDE.md` (the `.deb` names;
  `tests/test_meta.py` checks them);
- `SECURITY.md` (`X.Y.x (newest: X.Y.Z)`; `tests/test_meta.py` and
  `check_release.py` check it).

These are `version.files`, `version.mentions` and `app.metainfo` in
`docs/project-engineer.yml`. Between releases `__version__` is the next
release's `X.Y.Z-dev` (a Feature in Unreleased: the next minor), while
the metainfo, the `.deb` names and `SECURITY.md` keep naming the newest
release; the release drops the suffix and updates them all. A release file is titled `# vX.Y.Z` and
its status line is `*Released YYYY-MM-DD as tag vX.Y.Z.*`.

Before tagging: `make check`, then `make screenshots` (it also refreshes
the README's images). Build with `packaging/build-deb.sh` from the clean,
tagged tree; it writes `dist/proccoli_X.Y.Z_all.deb`,
`dist/proccoli-gui_X.Y.Z_all.deb` and `dist/proccoli_X.Y.Z_SHA256SUMS`,
which the GitHub release attaches, all three. The build is reproducible
(every file root's, every time the commit's: `SOURCE_DATE_EPOCH`), so the
same commit gives the same checksums (people install these as
root: the checksums let them check). Sign the tag (`git tag -s`) when
the maintainer has a signing key set up (`git config user.signingkey`);
otherwise `git tag -a`, and say so.

## Finishing checklist

- [ ] A new feature uses `mamadingleberry_app` for everything the library
      has; anything it lacked was asked about, and the answer followed
- [ ] New code is injectable and reaches the OS only through `SysRoot` /
      `System` / other injected seams
- [ ] Tests added or updated; `make check` passes (and `make screenshots`
      for visual changes)
- [ ] PLAN.md: the feature's or bug's file, its index line, *Unreleased*,
      test counts
- [ ] `docs/work-log.csv`: its row added, then marked done with its cost
      (`work_log.py`, in the plugin's `software-project/scripts/`)
- [ ] DESIGN.md: the section files, `DESIGN_UML.md` and `DESIGN_DB.md`
      match the code
- [ ] docs/USER-GUIDE.md (and README.md if a task changed): user-visible changes described;
      the README's links and pictures still work offline in *Help*
- [ ] Light refactoring done where the change touched messy code
- [ ] After a push or tag: `watch_checks.py` on that commit, and its
      result reported
- [ ] The response ends with `software-design`'s summary, test report and
      next steps, then a selection prompt for any decision left to the user

# Feature 70: Proccoli on the software-engineering 1.11.0 standards

Design note: [design/features/feature-70-the-software-engineering-1-11-0-standards.md](../../design/features/feature-70-the-software-engineering-1-11-0-standards.md)

*✅ Built; in Unreleased.*

**Asked for (2026-11-30):** "load the latest claude skill, analyze changes
between what standards we have and what's changed, implement them, and
then commit and push it for me".

**Goal:** Proccoli meets the `software-engineering` plugin's 1.11.0
standards (it was built to 1.0.0's): its settings in
`docs/project-engineer.yml`, the checks 1.11.0 ships run from its tests,
and the docs, CI and repository settings those standards ask for.

## Decided with the user (2026-11-30)

- **Platforms:** Ubuntu 24.04+ (tested), Debian 13+ and any recent Linux
  (expected to work); **x86_64 only** (packages stay `Architecture: all`:
  nothing is compiled).
- **Git:** commit and push only when asked (`git.commit`, `git.push`
  false).
- **The Claude statement:** "Proccoli was written with Claude (an AI
  assistant by Anthropic) in Claude Code, and is reviewed by its
  maintainer."
- **Versions:** semver. **Design before code:** on. **Compaction:**
  200 000 tokens, a reminder every 3 items.
- **Forge:** GitHub; add CI and apply 1.11.0's repository defaults.

## What changed between 1.0.0 and 1.11.0, and what it means here

| 1.11.0 standard | Proccoli before | Step |
|---|---|---|
| Settings in `docs/project-engineer.yml` (mode, commands, seams, platforms, version files, forge, privacy...) read by every check | none (its own skill only) | F70.1 |
| The release check (`check_release.py`) run from a test; release files titled `# vX.Y.Z`, status `*Released <date> as tag vX.Y.Z.*`; `SECURITY.md` "X.Y.x (newest: X.Y.Z)" | own version tests; titles "Proccoli X.Y.Z" | F70.2 |
| The Claude statement word for word: second in the README (a blockquote), at the top of the guide, in the About dialog | a *Disclaimer* section at the README's end | F70.3 |
| The README check (`check_readme.py`): sections in order, architectures named | architectures missing | F70.3 |
| The privacy check (`check_privacy.py`) from a test; `privacy.allow` for the public account and real dependencies | none | F70.4 |
| Standing sections with fixed names (`02-prior-art.md`, technology decisions with *Platforms*); overviews `DESIGN_SYSTEM.md`, `DESIGN_API.md`, `DESIGN_SECURITY.md` on a *Start here* line; three *Require Human Input* subsections with an intro and a Default bullet | prior art under another name; no Platforms; three overviews missing | F70.5 |
| The forge: CI running `commands.check`, issue and pull-request templates, the repository's settings (`check_forge.py`), checks watched after every push (`watch_checks.py`) | no CI | F70.6 |
| Compaction window in `.claude/settings.json` | none | F70.7 |
| Packaging: reproducible (`--root-owner-group`, `SOURCE_DATE_EPOCH`) | not reproducible | F70.8 |
| The project skill and `CLAUDE.md`: the settings, the checks, platforms, the decisions asked with a selection prompt | 1.0.0's | F70.9 |
| The work log's *Measurement* column and `group` | migrated earlier (M1, M2) | – |

**Cost:** 13.7 min; 58 model calls; 41,436 output tokens, 157,637 new input tokens, 11,893,605 cached input tokens re-read; ~$4.47 at API prices (`usage.py`, from the time it was logged).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F70.1 | `docs/project-engineer.yml`, every setting filled from the repository and the decisions above | `project_config.py check`: complete (full mode) |
| F70.2 | Release files retitled; `SECURITY.md` from the template's sections; `version.files` and `version.mentions` | `test_the_release_notes_and_version_mentions_agree` (`tests/test_standards.py`); `test_the_security_policy_supports_this_release` |
| F70.3 | The statement in the README (second), the guide's index (top), the About dialog's comments; *Not affiliated* kept; Requirements name x86_64 | `test_the_readme_follows_the_template`; the release check (its places) |
| F70.4 | `privacy.allow`: the public account and the two sibling repositories Proccoli depends on or names | `test_nothing_private_here` |
| F70.5 | `design/02-prior-art.md` (renamed); *Platforms* in technology decisions; `DESIGN_SYSTEM.md`, `DESIGN_API.md`, `DESIGN_SECURITY.md`; `DESIGN.md`'s *Start here* and its *Require Human Input* subsections | `tests/test_docs.py` |
| F70.6 | `.github/workflows/check.yml` (Ubuntu 24.04, the GTK packages, `make check`), issue forms, a pull-request template; `check_forge.py --apply` | CI passes on the push (`watch_checks.py`); `check_forge.py` reports no differences |
| F70.7 | `.claude/settings.json`: `env.CLAUDE_CODE_AUTO_COMPACT_WINDOW` | `project_config.py check` |
| F70.8 | `build-deb.sh`: `--root-owner-group`, `SOURCE_DATE_EPOCH` from the last commit | `test_the_same_commit_builds_the_same_bytes`, `test_every_file_belongs_to_root` (`tests/test_packaging.py`) |
| F70.9 | The proccoli-engineer skill, `CLAUDE.md` | – |

## Found while doing it

- The first CI run failed: the runner had no SVG image loader (`librsvg2-common`, now installed by the workflow), and its DejaVu fonts break the Overview's grid, [Bug 36](../bugs/bug-36-the-overview-s-grid-breaks-with-wider-fonts.md); CI stays red until that's fixed. The overviews' other findings are Bugs 37–40.

- **Requiring CI before merging would refuse direct pushes to `main`**
  (a GitHub ruleset's required status check has no bypass), which is
  how every release so far was pushed. `forge.branch.require_ci` is off
  until the user chooses: keep pushing to `main`, or work on branches
  and merge pull requests.
- **The About dialog's statement** is one constant, `AI_DISCLOSURE` in
  `ui/about_text.py`, on one line: the release check compares the text
  with its whitespace flattened, so a string split across lines wouldn't
  match.
- **The README** keeps under 150 lines: the statement replaced the old
  *Disclaimer* section, whose last sentence became *Not affiliated*.
- **lintian** isn't installed on the maintainer's machine, so the
  packages aren't linted yet.

# Bug 46: The user guide's README link goes to GitHub

Plan: [plan/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md](../../plan/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md)

*Fixed; in Unreleased.*

### Cause

The browser view serves the guide from the Markdown installed beside the
program (`web/guide.py`; Feature 75): `USER-GUIDE.md`, `user-guide/`
and the pictures they show. `README.md` isn't installed
(`packaging/build-deb.sh` ships only `LICENSE` under `usr/share/doc`,
and removes even that from `proccoli-gui`). `Guide.link` turns a link
to any other repository file into
`https://github.com/mamadingleberry/proccoli/blob/v<version>/<path>`,
so the index's README link (`../README.md`) opens
GitHub: online only, and outside the guide's own page style.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | Install `README.md` (and the pictures it shows) with the guide; `Guide` serves it as a page at `/guide/readme` | Offline, as *Help* promises; one renderer for both | A few more files in `proccoli-gui`; the README's own links (install, GitHub releases) stay external, which is right |
| 2 | Drop the README link from the guide's index | No code change | The short version is gone from *Help*; the source doc loses a useful link |
| 3 | Keep GitHub, but say it's online | Nothing to install | Still not offline |

Whichever option is chosen, `CLAUDE.md` and the `proccoli-engineer`
skill say where the README is read (option 1: online and offline from
*Help*), and the standards audit checks later changes against that
rule; the plan's *Considerations* list what each needs.

### Decision

Option 1, chosen by the user (2026-12-01, *Fix Bug 46*).

### The fix

- **Installed:** `packaging/install.sh` copies `README.md` into
  `/usr/share/proccoli/guide/` beside `USER-GUIDE.md`; uninstalling
  removes it with the folder. Every picture the README shows is one the
  guide shows already; `used_pictures` reads the README too, so a new
  README-only picture is installed as well.
- **Found:** `find_readme(root)`: `root/README.md` (installed), or
  `root.parent/README.md` (a checkout, where `root` is `docs/`).
- **Shown:** the page `readme` (`/guide/readme`). Its links are written
  from the repository's top, so it renders with `here = ".."`
  (`README_HERE`) relative to `docs/`; `_repo_path` turns any link into
  a repository path (None when it leaves the repository, or is
  absolute) and `_in_docs` into a `docs/`-relative one, so one rule
  serves the guide's pages and the README: `docs/user-guide/x.md` →
  `/guide/x`, `docs/screenshots/x.png` → `/guide/screenshots/x.png`,
  `../README.md` → `/guide/readme`, and the rest (`SECURITY.md`,
  `LICENSE`) → GitHub at the version's tag.
- **The logo** (`data/icons/…svg`) isn't a guide picture, so the page
  shows its description instead, as for any picture the guide lacks.
- **Without a README** (an older or partial install) the link goes to
  GitHub as before.

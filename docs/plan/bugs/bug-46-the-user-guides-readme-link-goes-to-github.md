# Bug 46: The user guide's README link goes to GitHub

Design note: [design/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md](../../design/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md)

*Fixed; in Unreleased.*

**Seen (2026-11-30):** by the user: "the help local web pages links to
the github readme rather than the packaged readme". *Help* opens the
guide offline (Feature 75), but the index's *README* link leaves for
GitHub, so it needs the network and shows a page outside the install.

**Cause:** the packages don't install `README.md`, and
`web/guide.py`'s `Guide.link` sends every link to a repository file
that isn't a guide page or picture to GitHub at the installed version's
tag (the design note has the detail). Proven by the regression tests
below, which failed before the fix.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B46.1 | `packaging/install.sh`: install `README.md` into the guide's folder (the `proccoli` package; the `.deb` build stages through it). Its pictures are the guide's already, and `guide_files.py` lists them from the README too | `test_packaging`: `test_the_user_guide_goes_with_the_recorder_and_is_found_there` reads `/guide/readme` and one of its pictures from an install |
| B46.2 | `web/guide.py`: the README is the page `readme` (`find_readme`: the guide's folder, or beside a checkout's `docs/`); links and pictures resolve through one repository path (`_repo_path`, `_in_docs`), so the README's `docs/…` links reach the guide's pages and pictures; a link to an absolute path gets none | `test_guide`: `test_the_readme_is_a_page_of_the_guide`, `test_the_readmes_links_into_docs_are_the_guides`, `test_without_a_readme_its_link_stays_on_github` |
| B46.3 | The user guide (*In a browser*), `DESIGN_API.md` (`/guide/readme`), Feature 75's design note | `test_docs` |
| B46.4 | `CLAUDE.md` (the README is also read offline from *Help*) and the `proccoli-engineer` skill (§3: the README ships with the guide, so its links and pictures must work offline; the finishing checklist) | `test_static`, `test_docs` |
| B46.5 | The standards audit (`audit.py`) checks each change against the local skill, so B46.4's rule is what it reads; the plugin's `check_readme.py` question goes to the plugin, not here | `audit.py` on the branch |

## Regression test

`tests/test_guide.py` `GuideTest.test_the_readme_is_a_page_of_the_guide`:
the index's link to `../README.md` becomes `/guide/readme`, and the page
shows the README's picture and links from the guide. It failed before
the fix (the link was `https://github.com/…/README.md`), passes after.
`tests/test_packaging.py`'s install test fails without the
`install.sh` line (no `/guide/readme` in an install) and passes with it.

## Considerations

- **CLAUDE.md and the local skill** describe the README as the page for
  people deciding to try Proccoli; once it's installed, it's also read
  offline from *Help*, by people who already have it. The fix keeps
  both describing that (B46.4), so later sessions don't add a README
  link or picture that only works on GitHub.
- **Local skill audits:** the standards audit checks finished work
  against `proccoli-engineer`'s rules, so an audit after the fix only
  catches an offline-broken README if the skill names the rule (B46.5).
  A test (B46.1–B46.2) backs the rule up for the links and pictures.

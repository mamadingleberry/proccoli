# Bug 46: The user guide's README link goes to GitHub

Design note: [design/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md](../../design/bugs/bug-46-the-user-guides-readme-link-goes-to-github.md)

*Open.*

**Seen (2026-11-30):** by the user: "the help local web pages links to
the github readme rather than the packaged readme". *Help* opens the
guide offline (Feature 75), but the index's *README* link leaves for
GitHub, so it needs the network and shows a page outside the install.

**Cause:** the packages don't install `README.md`, and
`web/guide.py`'s `Guide.link` sends every link to a repository file
that isn't a guide page or picture to GitHub at the installed version's
tag (the design note has the detail). Not yet proven by a failing test.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B46.1 | Install `README.md` beside the guide (`packaging/build-deb.sh`, `install.sh`, the checkout's layout), with the pictures it shows | `test_packaging` / `test_meta`: the README and its pictures are in `proccoli-gui` |
| B46.2 | `web/guide.py`: serve the README at `/guide/readme` and point links to it there; GitHub stays only for files that aren't installed | `test_web`: a guide link to `../README.md` becomes `/guide/readme` |
| B46.3 | The user guide (*Help*), `DESIGN_API.md` if the addresses are listed | `test_docs` |
| B46.4 | `CLAUDE.md` (the `README.md` line: it's also installed and shown offline by *Help*) and the `proccoli-engineer` skill (§3 *Docs*: the README ships with the guide, so its links and pictures must work offline, and a new README picture is installed; §5's release steps if the packages' file list is checked there; the finishing checklist) | `test_static` / `test_docs` still pass; the skill and `CLAUDE.md` agree |
| B46.5 | The audits: the standards audit (`audit.py`) reads each change against the local skill, so B46.4's rule is what makes it check the README offline; run `audit.py` after the fix and confirm Bug 46's checks pass. Whether the plugin's `check_readme.py` should know of an installed README is the plugin's question, raised there, not changed here | `audit.py` on the branch: Bug 46 passes |

## Regression test

To write first (`red-green-proof`): `tests/test_web.py`, the guide's
index rendered from an installed layout links the README at a
`/guide/` address, not `https://github.com/…`. It should fail on the
current code.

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

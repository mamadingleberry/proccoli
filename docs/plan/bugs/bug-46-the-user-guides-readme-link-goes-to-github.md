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

## Regression test

To write first (`red-green-proof`): `tests/test_web.py`, the guide's
index rendered from an installed layout links the README at a
`/guide/` address, not `https://github.com/…`. It should fail on the
current code.

# Feature 75: The user guide from the app

Plan: [plan/features/feature-75-the-user-guide-from-the-app.md](../../plan/features/feature-75-the-user-guide-from-the-app.md)

*✅ Built in v1.5.0.*

### Context

The guide lives in `docs/user-guide/` (12 Markdown pages, 72 KB, with
48 pictures, 3.7 MB). The window reaches it only through *About
Proccoli*'s *User Guide* link, which opens GitHub's copy on `main`: it
may describe a newer version than the one installed, and needs the
internet. F1 opens *Keyboard Shortcuts* (Feature 34); GNOME's HIG gives
F1 to *Help*.

### Options

| # | Where the guide shows | For | Against |
|---|---|---|---|
| *1 (recommended)* | **In the browser view**: the guide ships in the `proccoli` package (Markdown and pictures), and the browser view serves it as pages at `/guide/`, turned into HTML by a small display-free converter (only what the guide uses: headings, lists, tables, links, pictures, code). *Help* (F1) opens it through *Open in Browser*'s path | Works offline; always matches the installed version; reuses the browser view and its sign-in; `--url` and the terminal can reach it too | +3.7 MB in the package (or the pictures left out); a small Markdown converter to keep |
| 2 | **GitHub, at the installed version's tag** (`blob/v1.4.1/docs/USER-GUIDE.md`) | Tiny: a URL; GitHub renders it | Needs the internet; GitHub's page around it |
| 3 | **In a window of its own**, the Markdown drawn with GTK widgets | No browser | Tables and pictures are a lot of widget code; another dialog to keep |
| 4 | **GNOME Help (Yelp)**, the guide converted to Mallard | GNOME's own way, F1 into `help:proccoli` | A second copy of the guide in another format; Yelp isn't on every desktop |

**Also to decide:**

- **F1:** *Help* (GNOME's usual; *Keyboard Shortcuts* keeps Ctrl+?), or keep F1 on *Keyboard Shortcuts* and give *Help* none.
- **The pictures** (option 1): ship them all (3.7 MB), or ship the text only and link each picture to GitHub.

### Decision

**Chosen by the user (2026-11-30):** option 1, the browser view; F1
opens *Help* (*Keyboard Shortcuts* keeps Ctrl+?); the pictures ship.

### How it works

- **What ships:** `packaging/install.sh` puts `USER-GUIDE.md`,
  `user-guide/*.md`, the README and the pictures they show into
  `/usr/share/proccoli/guide/` (the `proccoli` package, beside the
  browser view), keeping the docs' folder layout so relative links
  still resolve. `packaging/guide_files.py` lists the files (the pages,
  and only the pictures they use). From a checkout, `docs/` is used.
- **`web/markdown.py`** (display-free): Markdown to HTML, only what the
  guide uses: headings (with GitHub's anchors), paragraphs, lists (nested,
  ordered), tables, block quotes, code blocks and spans, bold, italic,
  links, pictures, and the guide's `<img src alt>` lines. Everything is
  escaped; a link survives only as `http(s)`, `mailto` or what the guide
  maps it to. A `mermaid` flowchart becomes a list of its arrows
  ("the recorder → history.sqlite3: writes"), readable offline.
- **`web/guide.py`** (display-free): the guide's pages and pictures by
  name (`/guide/`, `/guide/<page>`, `/guide/screenshots/<file>`), each
  page wrapped in a small template (`static/guide.css`, no script).
  Links between pages become `/guide/…`, and the README is a page too
  (`/guide/readme`, [Bug 46](../bugs/bug-46-the-user-guides-readme-link-goes-to-github.md));
  a link to anything else in the repository (`SECURITY.md`, `LICENSE`)
  goes to GitHub at the installed version's tag.
  Only files listed when it started are served, so no path can leave the
  guide.
- **The server** answers `/guide/…` like the page's own files: no
  cookie needed (the guide holds no readings, and it's public), with the
  same `Host`, `Origin`, method and Content-Security-Policy checks.
- **The window:** *Help* (F1) in the main menu starts the socket like
  *Open in Browser* and opens `http://127.0.0.1:8737/guide/`, without the
  sign-in code (the guide doesn't need it, and the address bar keeps no
  secret): `BrowserView.open(done, guide=True)`, through
  `Application.open_in_browser(guide=True)`. A toast says when it can't.
  *Keyboard Shortcuts* keeps Ctrl+? only.
- **Where it's found:** `web/run.py`'s `open_guide()` looks beside the
  package (`share/proccoli/guide`, installed), then in a checkout's
  `docs/` (`guide.candidates`, `guide.find`); with neither, `/guide/`
  says it isn't installed.

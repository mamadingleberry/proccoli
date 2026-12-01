# Feature 75: The user guide from the app

Design note: [design/features/feature-75-the-user-guide-from-the-app.md](../../design/features/feature-75-the-user-guide-from-the-app.md)

*✅ Built (2026-12-01); ships in the next release.*

**Asked for (2026-11-30):** "add a feature to display the user guide"

**Goal:** the user guide is one click or key away in the window: a *Help* item in the main menu (GNOME's usual F1), opening the guide for the version that's installed.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F75.1 | `web/markdown.py`: the guide's Markdown to escaped HTML | `tests/test_guide.py`: every construct the guide uses, escaping, unsafe links dropped, the mermaid flowchart as arrows |
| F75.2 | `web/guide.py` and `static/guide.css`: pages and pictures by name, links mapped | Every real guide page renders; every link it makes resolves to a page, a picture, an anchor or GitHub at the tag; nothing outside the list is served |
| F75.3 | The server's `/guide/` routes | `tests/test_web.py`: the guide over HTTP, without a cookie, with the security headers; traversal refused |
| F75.4 | The window: *Help* (F1) in the main menu; *Keyboard Shortcuts* on Ctrl+? only; `BrowserView.open(done, guide=True)` | `OpenerTest`; the shortcuts and menu tests |
| F75.5 | `install.sh` and `packaging/guide_files.py`: the guide in the `proccoli` package | `tests/test_packaging.py`: the guide's pages and pictures are installed, and removed on uninstall |
| F75.6 | Docs: the user guide (the window's menu, accessibility's shortcuts, the browser), `DESIGN_API.md`, `DESIGN_SECURITY.md`, Feature 16's module table, the architecture overview | `tests/test_docs.py` |

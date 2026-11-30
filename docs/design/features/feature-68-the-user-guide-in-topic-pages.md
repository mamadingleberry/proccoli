# Feature 68: The user guide in topic pages, showing everything

Plan: [plan/features/feature-68-the-user-guide-in-topic-pages.md](../../plan/features/feature-68-the-user-guide-in-topic-pages.md)

*✅ Built; in Unreleased.*

The guide outgrew one file (740 lines). It is now an index,
`docs/USER-GUIDE.md` (kept at that path: the README, About and older
links point there), and a page per topic in `docs/user-guide/`, which
`tests/test_docs.py` treats like any index's folder. A page is a part of
the window or a task a reader looks for; each links back to the index.
Lightweight Mode's page compares the two modes from `Profile.lightweight()`
and its pinned settings.

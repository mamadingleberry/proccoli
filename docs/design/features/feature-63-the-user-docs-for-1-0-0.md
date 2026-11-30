# Feature 63: The user docs for 1.0.0

Plan: [plan/features/feature-63-the-user-docs-for-1-0-0.md](../../plan/features/feature-63-the-user-docs-for-1-0-0.md)

*✅ Built; in v1.0.0.*

Documentation only. The diagrams are Mermaid, so GitHub draws them; the
README's is five boxes for someone deciding to try Proccoli, the
guide's adds the history file, the administrator helper and the export,
with what flows between them. Every picture comes from `make
screenshots` (made-up demo devices; `--watch` drawn by
`tests/ui/terminal_shot.py`), so a release refreshes them all.
`SECURITY.md`'s supported series is checked against `__version__`, so
the release that bumps the minor or major version updates it.

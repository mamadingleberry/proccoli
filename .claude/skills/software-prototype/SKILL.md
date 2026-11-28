---
name: software-prototype
description: A lighter software-project for trying an idea fast - a smoke test, one PROTOTYPE.md, the OS behind seams so it can grow up, on its own branch and folder; and a checklist for turning a kept prototype into a Feature. Use when the user asks for a prototype, a spike, a proof of concept or a quick try of an idea, not a finished feature.
---

# Prototypes: from an idea to something to try, fast

A prototype answers "is this worth building?" as cheaply as possible. It
keeps what makes the answer trustworthy and the later work cheap, and
drops the rest. When the user asks for a finished feature, use
`software-project` instead.

## Always kept

- **Its own place:** a branch `prototype/<name>` and a folder
  `prototypes/<name>/` (in a new repository when it isn't about this
  one). Never mixed into `main` or the project's own code unasked, so the
  project's stricter checks don't block it and it can be thrown away
  whole.
- **Runs from a clean checkout** with one documented command.
- **A smoke test:** one automated check that the main path runs and
  gives the expected kind of result. Unit tests only for logic that's
  tricky or that the answer depends on.
- **Seams where the OS is touched** (files, processes, the network,
  time): behind a small object passed in, so tests can fake it and the
  code can graduate without a rewrite. No other layering rules.
- **No secrets committed; nothing published or pushed without asking;
  timestamps in UTC.**
- **Quiet test runs** (`software-testing`).

## Dropped (until it graduates)

- Feature and bug files, index rows, release notes.
- The design and plan docs, UML and database overviews, the user guide.
- Full test suites, coverage, static checks, screenshots.
- Light refactoring beyond keeping it readable.

## `PROTOTYPE.md` (the only document)

In `prototypes/<name>/`, one screen:

1. **The idea** and the question it answers.
2. **How to try it:** the command, and what to look for.
3. **What's faked or skipped**, so nobody mistakes it for finished.
4. **What we learned** (filled in as it's tried).
5. **Next:** keep (graduate), change, or drop.

## The end of a prototype response

The same three parts as always (`software-design`), shorter:
**Summary** (what it does now, how to try it, the time and tokens spent),
**Test report** (the smoke test's result), **Next** (keep, change or
drop, and what to try next).

## Graduating a kept prototype

1. A Feature file with the decisions the prototype settled
   (`software-design`, *Tracking work*), and its design note.
2. The code moves into the project's own structure, behind its seams and
   layers; the prototype folder goes.
3. The project's tests: unit, UI smoke, static; the full suites pass.
4. The docs: design sections touched, the user guide, the index rows.
5. It ships like any feature, in the next release.

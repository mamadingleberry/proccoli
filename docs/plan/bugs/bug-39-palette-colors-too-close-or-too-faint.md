# Bug 39: Some palette colors are too close or too faint

Design note: [design/bugs/bug-39-palette-colors-too-close-or-too-faint.md](../../design/bugs/bug-39-palette-colors-too-close-or-too-faint.md)

*Open.*

**Seen (2026-11-29):** found while writing the system overview: the *System* palette's dark-style colors are hard to tell apart under protanopia and deuteranopia (ΔE about 4 for some pairs), and many series colors are under 3:1 contrast on light backgrounds. No test checks either.

**Cause:** palettes were chosen by eye; nothing measures them.

## Steps

To plan when it's fixed, with a regression test that fails first.

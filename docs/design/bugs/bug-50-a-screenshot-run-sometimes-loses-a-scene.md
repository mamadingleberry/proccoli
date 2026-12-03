# Bug 50: A screenshot run sometimes loses a scene

Plan: [plan/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md](../../plan/bugs/bug-50-a-screenshot-run-sometimes-loses-a-scene.md)

*Open.*

### Cause

Not found yet. A full `tests/ui/shoot.py` run on the headless Broadway display takes about 15 minutes and loses one or two scenes at random, then exits 1 because `main()` returns 1 when any `shoot()` is false. Nothing says which scene failed or why. A scene that misses its moment to settle, or a demo reading that arrives late, would fit; so would the display itself.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | First make `shoot.py` say which scene failed and why, then fix the cause it shows | a fix aimed at the real cause | two steps |
| 2 | Retry a failed scene once | quick | hides the cause; a real failure is retried too |

### Decision

Not decided yet.

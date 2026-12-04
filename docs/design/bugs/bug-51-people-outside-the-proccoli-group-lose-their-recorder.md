# Bug 51: People outside the proccoli group lose their recorder

Plan: [plan/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md](../../plan/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md)

*Open.*

### Cause

`metrics.run` hands every person's recorder `watch_machine_recorder`, and `Collector._machine_appeared` stands it down as soon as the machine recorder owns the name on the system bus. Nothing checks whether this person may read the machine recorder (the `proccoli` group, the same test `metrics_bus.find_recorder` uses), so someone outside the group loses their own recorder and can't use the machine's.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | Stand down only when this person may read the machine's history | Matches the guide and the readers' rule: whoever follows the machine's recorder doesn't need their own, and nobody else loses theirs | Two recorders read the devices on such a machine (the machine's and the non-member's) |
| 2 | Keep it, and change the guide: only members see readings while the machine recorder runs | No code change | People outside the group get nothing, which the administrator may not expect |

### Decision

Not decided yet.

# Bug 51: People outside the proccoli group lose their recorder

Plan: [plan/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md](../../plan/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md)

*✅ Fixed (2026-12-04); in Unreleased.*

**Project overview window:** nothing: no new work-log data.

### Cause

`metrics.run` hands every person's recorder `watch_machine_recorder`, and `Collector._machine_appeared` stands it down as soon as the machine recorder owns the name on the system bus. Nothing checks whether this person may read the machine recorder (the `proccoli` group, the same test `metrics_bus.find_recorder` uses), so someone outside the group loses their own recorder and can't use the machine's.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | Stand down only when this person may read the machine's history | Matches the guide and the readers' rule: whoever follows the machine's recorder doesn't need their own, and nobody else loses theirs | Two recorders read the devices on such a machine (the machine's and the non-member's) |
| 2 | Keep it, and change the guide: only members see readings while the machine recorder runs | No code change | People outside the group get nothing, which the administrator may not expect |

### Decision

Option 1, chosen by the user (2026-12-04). `Collector` takes
`machine_history` (default `machine_history_path(os.environ)`), and
`_machine_appeared` stands down only when
`context.system.readable(machine_history)`, the same test
`metrics_bus.find_recorder` makes, so a reader and its recorder always
agree. Otherwise it logs that the machine recorder started and this
person's keeps recording.

# Bug 51: People outside the proccoli group lose their recorder

Design note: [design/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md](../../design/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md)

*✅ Fixed (2026-12-04); in Unreleased.*

**Seen (2026-12-04):** while building [Feature 44](../features/feature-44-one-recorder-client-for-every-reader.md)'s one rule for which recorder a reader follows. When the machine recorder runs (`proccoli-system.service`), every person's own recorder stands down (`Collector._machine_appeared`), including people outside the `proccoli` group. They may not read the machine recorder, so their window, `--watch` and browser view have no readings and no new history. The user guide (*Files and privacy*) says "Everyone else keeps their own recorder and history, as before."

**Cause:** in the [design note](../../design/bugs/bug-51-people-outside-the-proccoli-group-lose-their-recorder.md#cause).

## Steps

| Step | Create / change | Test |
|---|---|---|
| ✅ B51.1 | A person's recorder stands down only when that person may read the machine's history (`System.readable(machine_history_path())`, the same test as `find_recorder`) | `tests/test_metrics.py`: with the machine recorder appearing, a member's recorder exits superseded and a non-member's keeps recording (red first) |
| ✅ B51.2 | The user guide and `DESIGN_SECURITY.md` say the same | `make check` |

## Regression test

`tests/test_metrics_service.py` `test_someone_outside_the_group_keeps_their_own_recorder`: red before the fix (`[4321] != []`), green after, red again with the check taken out; `test_a_persons_recorder_leaves_for_the_machines` now gives the member a readable machine history.

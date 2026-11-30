# Bug 40: A few labels break the wording rules

Plan: [plan/bugs/bug-40-ui-wording-slips.md](../../plan/bugs/bug-40-ui-wording-slips.md)

*Fixed; in Unreleased.*

**Cause in the code:** `ui/dialogs/preferences_system.py` ("No GPUs found"), `ui/pages/overview.py` ("No data", "No devices yet"), `ui/dialogs/launch_auth.py` ("Don't ask at start-up").

**Fix:** the strings above, and every "start-up" and "grey" in the code, tests and user guide. Two static tests keep it: `test_american_spelling` (colour, behaviour, favourite, start-up, licence, grey in `src/`) and `test_empty_states_are_title_case` (a `label=` or `title=` of up to four words starting "No").

# Bug 40: A few labels break the wording rules

Plan: [plan/bugs/bug-40-ui-wording-slips.md](../../plan/bugs/bug-40-ui-wording-slips.md)

*Open.*

**Cause in the code:** `ui/dialogs/preferences_system.py` ("No GPUs found"), `ui/pages/overview.py` ("No data", "No devices yet"), `ui/dialogs/launch_auth.py` ("Don't ask at start-up").

**Fix:** "No GPUs Found", "No Devices Yet", "No Data", "Don't ask at startup"; the static test's British-spelling list gains "start-up".

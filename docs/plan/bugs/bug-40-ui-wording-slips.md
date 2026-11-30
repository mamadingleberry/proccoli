# Bug 40: A few labels break the wording rules

Design note: [design/bugs/bug-40-ui-wording-slips.md](../../design/bugs/bug-40-ui-wording-slips.md)

*Fixed; in Unreleased.*

**Seen (2026-11-29):** found while writing the system overview: "No GPUs found" and "No devices yet" aren't in title case like the other empty states, the Overview says "No data" where the rest of the app says *No Data*, and "Don't ask at start-up" is British.

**Cause:** strings written before the wording rules; no test checks them.

## Steps

| Step | Create / change | Test |
|---|---|---|
| B40.1 | "No GPUs Found", "No Devices Yet", "No Data" | `UserTextTest.test_empty_states_are_title_case` (`tests/test_static.py`) |
| B40.2 | "startup", "Ask for Administrator Rights at Startup", "grayed out" (American) in the code, its comments, the tests and the user guide | `UserTextTest.test_american_spelling` |

**Proof:** both red ("No devices yet"; "start-up" in `app.py`); green; the two strings put back, red again; restored, green. The spelling test also found "grey" in four places, one of them a visible subtitle.

**Cost:** Bugs 36–40 measured together: 10.1 min; 66 model calls; 42,284 output tokens, 153,509 new input tokens, 8,104,344 cached input tokens re-read; ~$3.69 at API prices.

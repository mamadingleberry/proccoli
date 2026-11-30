# Bug 40: A few labels break the wording rules

Design note: [design/bugs/bug-40-ui-wording-slips.md](../../design/bugs/bug-40-ui-wording-slips.md)

*Open.*

**Seen (2026-11-29):** found while writing the system overview: "No GPUs found" and "No devices yet" aren't in title case like the other empty states, the Overview says "No data" where the rest of the app says *No Data*, and "Don't ask at start-up" is British.

**Cause:** strings written before the wording rules; no test checks them.

## Steps

To plan when it's fixed, with a regression test that fails first.

# Bug 32: A group member can exhaust or forge the machine recorder's GPU details

Plan: [plan/bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md](../../plan/bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)

*Fixed in v0.10.0.*

**Cause:** `AttachDetail` open to the whole group on the system bus, and
no size limit in `JsonStreamParser`.

**Fix:** two layers. The bus policy denies `AttachDetail` to the group;
the recorder itself, serving the system bus (`MetricsService.unicast`),
asks the bus daemon for the caller's uid (`caller_uid`) and refuses
anyone but root. Every stream parser drops an unfinished object past
1 MiB (`MAX_OBJECT_BYTES`), which also bounds the time spent re-reading.

**Trade-off:** a group member's window can no longer hand the machine's
recorder Intel per-engine details it started with their password; root
can. The window shows that the recorder couldn't take them.

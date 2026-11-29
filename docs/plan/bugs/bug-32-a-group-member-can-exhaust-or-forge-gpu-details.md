# Bug 32: A group member can exhaust or forge the machine recorder's GPU details

Design note: [design/bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md](../../design/bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)

*Fixed in v0.10.0.*

**Seen:** [Investigation 1](../investigations/investigation-01-security-root-sudo-and-privilege-escalation.md), finding S4. The user: "Fix the High and
Medium ones".

**Cause:** on the system bus any `proccoli` group member could call
`AttachDetail` with any file descriptor. `JsonStreamParser` kept an
unbounded buffer and re-read all of it on each read, so a never-closed
`{` grew the machine recorder's memory and CPU without limit; and the
stream's readings went into the history every member sees.

## Steps

| Step | Do | Test |
|---|---|---|
| B32.1 | `JsonStreamParser` drops an unfinished object past `max_bytes` (1 MiB) and carries on | `test_an_object_that_never_ends_is_dropped`, `test_the_cap_leaves_real_objects_alone` (`tests/test_igt_jsonstream.py`) failed before, pass after |
| B32.2 | On the system bus the recorder takes `AttachDetail` from root only (asks the bus for the caller's uid) | `test_on_the_system_bus_only_root_attaches_a_stream` failed before, passes after |
| B32.3 | The D-Bus policy denies `AttachDetail` to the group (after its allow, so it wins) | `test_the_machine_bus_policy` failed before, passes after; `test_dbus_daemon_reads_the_policy` |

**Cost:** Bugs 30–32 fixed together: 7.8 min; 32 model calls; 30,953 output tokens, 609,345 new input tokens, 18,857,649 cached input tokens re-read; ~$7.44 at API prices (all three).

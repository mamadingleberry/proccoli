# Feature 25: A recorder for the whole machine

Plan: [plan/features/feature-25-a-recorder-for-the-whole-machine.md](../../plan/features/feature-25-a-recorder-for-the-whole-machine.md)

*🚧 In progress* (F25.1–F25.2 built). Option C of [Feature 22's design](feature-22-recording-from-boot.md).

```mermaid
flowchart LR
    B["boot"] --> S["proccoli-system.service<br/>(User=proccoli)"]
    C["/etc/proccoli/recorder.conf"] --> S
    S --> H[("/var/lib/proccoli/history.sqlite3<br/>0750, group proccoli")]
    S --> N["system bus name<br/>(readings for windows)"]
    H --> W1["a window of someone<br/>in the proccoli group (read-only)"]
    H --> WEB["Web GUI (Features 16, 17)"]
    U["per-user proccoli"] -. "machine recorder serves:<br/>stands down" .-> N
    O[("a person's own history<br/>(before the machine one)")] --> W1
```

- One writer for the machine; per-user recorders find its bus name and
  leave, as a second per-user recorder does now (Bug 15).
- A window reads the machine history and, for the times before it
  started, the person's own history. Both are opened read-only.

## Decisions

### A fixed system user, not `DynamicUser=`

**Status:** accepted (2026-11-29).

**Context:** the history has to be readable by a group of people.
`DynamicUser=` keeps the state directory under `/var/lib/private/`
(`0700` root).

**Decision:** a `proccoli` system user and group made by the package,
`StateDirectoryMode=0750`; people who should see the machine's history
are added to the group.

**Consequences:** the package has a postinst step. The unit loses
`DynamicUser`'s automatic sandboxing, so the hardening options are set
by hand (`ProtectSystem=strict`, `ProtectHome=yes`, `NoNewPrivileges=yes`).

### Settings from `/etc`, shown read-only

**Status:** accepted (2026-11-29).

**Context:** the update interval and the history's limits are per user
(GSettings) today. A machine recorder isn't anyone's session.

**Decision:** `/etc/proccoli/recorder.conf` (key-file format), read
through `SysRoot`. Preferences shows the values in use, read-only, with
a note.

**Consequences:** an administrator edits a file and restarts the unit.
Nothing in the window can change machine settings.

### Other users' processes: totals and names only

**Status:** accepted (2026-11-29).

**Context:** reading other users' command lines needs
`CAP_SYS_PTRACE`, which would let the recorder see more than any user can.

**Decision:** no extra rights. Their processes count towards the totals
and keep their names, without command lines.

| Option | For | Against |
|---|---|---|
| **Totals and names** | No extra rights | Less detail about other people's processes |
| `CAP_SYS_PTRACE` | Full detail | The recorder becomes a way to read everyone's command lines |
| No processes | Smallest | Loses the busiest-processes history |

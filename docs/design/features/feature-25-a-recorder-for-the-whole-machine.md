# Feature 25: A recorder for the whole machine

Plan: [plan/features/feature-25-a-recorder-for-the-whole-machine.md](../../plan/features/feature-25-a-recorder-for-the-whole-machine.md)

*✅ Built; in v0.10.0.* Option C of [Feature 22's design](feature-22-recording-from-boot.md).

```mermaid
flowchart LR
    B["boot"] --> S["proccoli-system.service<br/>(User=proccoli)"]
    C["/etc/proccoli/recorder.conf"] --> S
    S --> H[("/var/lib/proccoli/history.sqlite3<br/>0750, group proccoli")]
    S --> N["system bus name<br/>(readings for windows)"]
    H --> W1["a window of someone<br/>in the proccoli group (read-only)"]
    H --> WEB["Web GUI (Features 16, 17)"]
    U["per-user proccoli<br/>(a group member)"] -. "machine recorder serves:<br/>stands down" .-> N
    O[("a person's own history<br/>(before the machine one)")] --> W1
```

- One writer for the machine; a group member's own recorder finds its
  bus name and leaves, as a second per-user recorder does (Bug 15).
  Someone outside the group can't read the machine's history, so theirs
  keeps recording (Bug 51).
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

### Signals to subscribers only

**Status:** accepted (2026-11-29).

**Context:** on the session bus every listener is the same person. On
the system bus a broadcast signal reaches anyone who subscribes to it,
and a GPU's readings include other people's processes.

**Decision:** on the system bus (`MetricsService.unicast`), `Readings`,
`DeviceAdded` and `DeviceRemoved` go to each subscriber by name; the
policy lets only the `proccoli` group (and root) call `Subscribe`.

**Consequences:** one message per subscriber per update instead of one;
there are few.

### The window chooses once, and merges the two histories

**Status:** accepted (2026-11-29).

**Context:** a person in the group has two histories: their own from
before the machine recorder, and the machine's.

**Decision:** at start (`machine_config.choose_recorder`), the window
follows the machine recorder when it serves and its history is
readable; graphs fill from the machine's history, and from the person's
own for the slots before the machine's first session
(`HistoryStore(earlier=...)`). Otherwise it follows the person's own, as
before.

**Consequences:** a window opened before the machine recorder started
keeps following the person's recorder (which has left) until it's opened
again.

```mermaid
sequenceDiagram
    participant W as Window (Application)
    participant SB as system bus
    participant MR as machine recorder
    participant UR as person's recorder
    W->>SB: NameHasOwner(APP_ID.Metrics)?
    W->>W: /var/lib/proccoli/history.sqlite3 readable?
    alt both
        W->>MR: Devices(), Subscribe() (system bus)
        MR-->>W: Readings (to this subscriber only)
        W->>W: graphs: machine history, own history before it
    else
        W->>UR: as before (session bus)
    end
    MR-->>UR: appears on the system bus: UR leaves (status 3)
```

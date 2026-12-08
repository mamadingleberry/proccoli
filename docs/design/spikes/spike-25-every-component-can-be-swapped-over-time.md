# Spike 25: Every component can be swapped over time

Plan: [plan/spikes/spike-25-every-component-can-be-swapped-over-time.md](../../plan/spikes/spike-25-every-component-can-be-swapped-over-time.md)

*✅ Answered (2026-12-03); the user accepted the recommendations.*

### Context

Proccoli's history is keyed on device IDs that are mostly kernel names (`drive-sda`, `network-eno1`, a GPU's PCI slot). When a part is swapped, the new one often gets the old name, so its readings continue the old part's line as if nothing happened; when a part moves, its history splits. [Feature 49](../features/feature-49-stable-device-identity.md) proposes IDs from the hardware itself, and [Feature 85](../features/feature-85-previously-seen-bluetooth-devices-and-their-history.md) remembers Bluetooth devices that have gone. This Spike asks the general question: every part, remembered over the machine's life.

Questions to answer:
- What identifies each kind of part, without root where possible, and what's the fallback when nothing does (a virtual drive, memory without readable serials)?
- What's a swap, and what's only a change (a drive's firmware update, a renamed network interface, a GPU in another slot)?
- Should a part's history follow the part (a drive moved to another machine and back) or the slot (*the machine's main drive*)? Or both: the part, and the role it fills?

### Database design

To analyze (I25.2), each with options, a recommendation and an ER diagram:

- **Identity:** a `part` table (kind, stable identity, model, serial hashed or not, first and last seen) apart from the readings' tables, so a part is listed when it's gone. How Feature 85's `bluetooth_device` table becomes one case of it, not a table per kind.
- **Roles:** an optional `slot` or role (*Processor*, *Main Drive*, *Battery*) that a part fills from one time to another, so a graph can show "this machine's battery" across two batteries, with the swap marked.
- **Readings:** per-part tables (as now, `d_<id>` with `_m` and `_h`) or one long table keyed by part; what each costs in size, query speed for a graph over months, and housekeeping with many parts over years.
- **Properties over time:** `device_info` already keeps a description from a time on; whether that holds firmware versions, capacity and health so a change is a row, not a new part.
- **Privacy:** serials and MACs identify hardware; hashed with the history's secret as Bluetooth addresses are, or kept for the user's own use (warranty, a drive's serial) and left out of exports.
- **Migration:** from version 2 (and 3, if Feature 85 comes first): today's `d_<kernel name>` tables matched to parts by what's readable now; what happens to history that can't be matched.
- **Retention:** a part gone for a long time: kept as long as its readings (Feature 85's rule), summarized harder, or forgotten by the user.
- **Several machines:** how this meets Feature 53 (a history per machine) and the Web GUI's machines (Feature 17): a part identity unique across machines.

### GUI design

To analyze (I25.3), each with options, a recommendation and a sketch:

- **Where past parts appear:** on each kind's page (*Drives* lists *Previously Fitted*), one *Hardware History* page for the whole machine, or both; the sidebar showing only what's fitted now.
- **A swap on a graph:** a marker at the time of the swap, with the old and new part's names; whether a role's graph runs on across the swap or stops and starts.
- **A part's page when it's gone:** the same page, its readings stopped at *Last Seen*, its details from then; how it differs at a glance from a part that's there but idle.
- **Telling the user:** a notice when Proccoli sees a new part in a role (*New Drive Found*), or nothing until asked.
- **Forgetting and naming:** *Forget*, and naming a part (*Old SSD*), since model names repeat.
- **Lightweight Mode, the terminal and the browser views:** what each shows of past parts.
- **Words:** *Previously Fitted*, *Removed*, *Last Seen*, *Replaced by*; checked against VOICE.md and with Feature 85's *Previously Connected*.

### Tests and the demo: none, one and several of each

The user asked (2026-12-03) that the Spike plan the tests and the demo for **none, one and several of each kind of part**, and for a part swapped while history is kept (the processor replaced, so its database entry changes). To analyze (I25.4):

- **The three counts, for every kind:** processor (one, or several sockets), memory (no readable modules, one, several), graphics cards, drives, network adapters, batteries (none on a desktop), Bluetooth adapters and devices. Each page, the sidebar group, the Overview, Lightweight Mode, `--watch` and the browser view must look right with none (an empty state, *No Drives Yet*, or the entry hidden), one and several.
- **Swaps over time:** for each kind, a test where one part is replaced by another while the history is kept: the old part's rows stay with it, the new part gets a new identity, the role's graph shows the swap, and settings keyed on the old part (its color, graph type, sidebar order) are carried over or not, as the database design decides. The processor swap is the first example: a new model means a new part, not new readings on the old one.
- **Fixtures:** a `SysRoot` fixture set per kind for none, one and several, and a history file that has seen a swap, so tests and screenshots share them.
- **The demo must switch between the three counts in every page:** options to compare:
  - a *Demo* menu (or a row in each page's menu, shown only in `--demo`) with *None*, *One* and *Several* for that kind, changed live;
  - a global switch for all kinds at once, plus per-page overrides;
  - command-line options (`--demo-drives=0|1|3`) for screenshots and tests, with the menu for people.
  The made-up computer's history includes a swap of each kind (a processor upgraded last month, a drive replaced), so past parts and swap markers show in the demo and the screenshots.
- **The library:** the fixtures, the demo switch and the empty states are candidates for `mamadingleberry-app` (other apps have the same need); per the project's rule, anything the library lacks is asked about before it's built.

### Findings

**What Proccoli keys on now.** Every device's ID is a kernel name or a fixed word: `cpu`, `memory`, `drive-<name>`, `net-<iface>`, `battery-<name>`, `bluetooth-<hci>`, and a GPU's slot. The history's tables (`d_<id>`) and the settings that name devices (`sidebar-order`, `sidebar-minimized`, `sidebar-graph-types`, the group lists) use the same IDs. Only `memory` and `drive` readers note a model; nothing reads a serial number. So a swapped part continues its predecessor's lines today, and the history can't tell.

**What each kind can be told apart by** (I25.1; to confirm on real machines when built):

| Kind | Identity | Readable without root | Fallback | Not a swap |
|---|---|---|---|---|
| Processor | vendor, family, model, stepping, model name (`/proc/cpuinfo`); sockets | yes | — | microcode, frequency limits |
| Memory | each module's serial, part number, size, slot (SMBIOS type 17) | through udev's `MEMORY_DEVICE_*` properties (systemd 248+, Ubuntu 24.04 has 255); the raw tables are root-only | the total and type only: a change in the total is a swap of "the memory" | — |
| Drive | WWN (`device/wwid`), serial (NVMe `device/serial`; SATA through udev's `ID_SERIAL`) | yes | model and size | firmware, partitions, kernel name |
| Graphics card | PCI vendor, device and subsystem IDs, and slot | yes | — (the same model in the same slot looks the same: accepted) | driver, firmware |
| Network adapter | permanent MAC (`ETHTOOL_GPERMADDR`, unprivileged) | yes | the current MAC when it isn't randomized | interface name |
| Battery | manufacturer, model, serial, design capacity (`power_supply`) | yes | model and design capacity | charge, health, cycles |
| Bluetooth adapter / device | address (hashed, as now) | yes | — | name, codec |
| The board, the machine | DMI board vendor and name (`/sys/class/dmi/id`); serials and UUID are root-only | partly | `/etc/machine-id` (changes with a reinstall) | BIOS version |

A part's **identity** is then `kind` plus a keyed hash of those fields, with `meta.device-key` as Bluetooth's addresses already are. What isn't identity (firmware, health, BIOS) is a property over time in `device_info`.

**The library.** `mamadingleberry_app.core.history_db.HistoryDb` already holds the same schema 2 as Proccoli's (the migration's M6 moves Proccoli onto it), and `mockdata.tree.Machine` makes a made-up `/proc` and `/sys` with a number of processors, memory and programs, but no counts of drives, network adapters, batteries or graphics cards, and no swaps. The library has no part identity, no roles, no swaps and no demo switch for counts. By the project's rule, where these go is the user's to decide.

### Answer

**Database: parts and roles (recommended).**

```mermaid
erDiagram
    part {
        TEXT key PK "kind + keyed hash of its identity"
        TEXT kind
        TEXT model "shown; never a serial"
        TEXT label "the user's name for it, optional"
        INTEGER first_seen "UTC ms"
        INTEGER last_seen "UTC ms, moved forward at each commit"
    }
    role {
        TEXT id PK "today's device ID: cpu, drive-nvme0n1, battery-BAT0"
        TEXT kind
    }
    fitting {
        TEXT role PK
        INTEGER start PK "UTC ms"
        INTEGER end "UTC ms; null while fitted"
        TEXT part
    }
    device {
        TEXT tbl PK "d_<part key>"
        TEXT id "the part key"
    }
    part ||--o{ fitting : "is fitted in"
    role ||--o{ fitting : "is filled by"
    part ||--|| device : "its readings"
```

- **Readings follow the part:** each part has its own `d_`, `_m` and `_h` tables, as each device has now, so roll-ups, retention, the size cap and export work unchanged. A long table keyed by part was weighed and rejected: it rewrites every query and the roll-up code for no gain at Proccoli's scale.
- **Roles are today's device IDs.** A role's graph is its fittings' parts, joined by time, with a marker at each change; the settings keyed on IDs (sidebar order, graph types, groups) keep working, keyed on roles. A part moved to another role (a drive to another slot) keeps its history.
- **Bluetooth devices** ([Feature 85](../features/feature-85-previously-seen-bluetooth-devices-and-their-history.md)) are parts too, with no role: its `bluetooth_device` table becomes `part`.
- **Privacy:** identities are hashed; models are kept; serials are shown live in *Technical Details* and never written. Exports carry the model and the label.
- **Retention:** Feature 85's rule for every part: kept while it has readings, plus *Forget*; housekeeping drops a part with no readings left, its fittings and its tables.
- **Migration to schema 3:** each `d_<id>` table becomes the part fitted in that role now, fitted since the table's first row; swaps before the migration can't be seen and aren't guessed. Numbered, tested migrations come from [Feature 53](../features/feature-53-a-history-per-machine-with-schema-migrations.md); this replaces [Feature 49](../features/feature-49-stable-device-identity.md)'s plan to rename tables to hardware IDs.
- **Several machines:** a history is one machine's (Feature 53), so a part key needs no machine in it.

**GUI (recommended).**

- **Where past parts appear:** on their kind's page (or the group's), a *Previously Installed* list, each with its model, label, *Installed* and *Removed* dates; a row opens the part's own page with its graphs up to *Last Seen*. The sidebar shows only what's there now. *Previously Installed*, not *Fitted* (American usage, VOICE.md); Bluetooth keeps *Previously Connected*.
- **A swap on a graph:** the role's graph runs on across the swap, with a thin vertical marker; hovering it says "Replaced: Old SSD → Samsung 990 Pro". The part's own page shows only its own readings.
- **A part's page when it's gone:** the same page, its graphs ending at *Last Seen*, a banner "This drive was removed on Nov 3", its details from then, and *Forget…* and *Rename…* in its menu.
- **Telling the user:** a dismissible banner on the role's page the first time a new part is seen ("A new processor was found: it replaced the Ryzen 5 3600 on Dec 1"); no desktop notification.
- **Lightweight Mode** lists past parts without their graphs; `--watch` shows only what's there; the browser view follows once Feature 17's pages exist.

**Tests and the demo (recommended).**

- **Counts per kind:** the made-up machine takes a count per kind (processors' sockets, memory modules, drives, graphics cards, network adapters, batteries, Bluetooth adapters and devices) and a list of swaps with times. *None* for the processor and memory means *can't read it* (their error state), since a computer without them doesn't run; for every other kind, the page's empty state (*No Drives Yet*) or the entry hidden.
- **The test matrix:** for every kind × none, one and several: the page, the sidebar group, the Overview, Lightweight Mode and `--watch` (smoke tests, parametrized); for every kind, a swap: the old part's history stays, the new part has its own, the role's graph marks it, the role's settings stay. The processor swap first.
- **The demo's switch, in every page:** in `--demo` only, a *Demo* button in each page's header with *None*, *One* and *Several* for that page's kind, applied live, and a *Swap Part* item that swaps one now; `--demo-count drive=0,battery=3` sets them at start, for screenshots and tests. The demo's history has a swap of each kind (a processor upgraded last month, a drive replaced a week ago).
- **The screenshots** add a none and a several scene for each kind and a swap marker scene.

**Features to make from this** (I25.5), in order, once the user approves:

1. **The demo and tests for none, one and several of each kind** (counts per kind, the demo's switch, the test matrix): first, so the rest is built against them.
2. **Part identity per kind** (the readers report identity and model; replaces Feature 49).
3. **Parts and roles in the history** (schema 3, after Feature 53's migrations and the migration's M6).
4. **Past parts and swaps in the window** (*Previously Installed*, the swap marker, the part's page, *Forget*, *Rename*, the banner).
5. **Feature 85** rebuilt on 3 and 4: Bluetooth devices as parts.

**Decided by the user (2026-12-03):** the recommendations above, logged as [Features 86](../features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md), [87](../features/feature-87-part-identity-for-each-kind.md), [88](../features/feature-88-parts-and-roles-in-the-history.md) and [89](../features/feature-89-past-parts-and-swaps-in-the-window.md), with Feature 85 rebuilt on them and Feature 49 cancelled. All three of these go in the library (the user's answer to the project's rule):
- Part identity, roles and fittings: in the library's `core.history_db` (recommended: any app's sensors can be swapped), or in Proccoli.
- Counts per kind and swaps: in the library's `mockdata.tree.Machine` (recommended), or in Proccoli's `DemoRoot`.
- The demo's *None / One / Several* switch: a library widget (recommended, other apps' demos need it), or Proccoli's.

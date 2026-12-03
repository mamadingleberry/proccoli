# Spike 25: Every component can be swapped over time

Plan: [plan/spikes/spike-25-every-component-can-be-swapped-over-time.md](../../plan/spikes/spike-25-every-component-can-be-swapped-over-time.md)

*💡 Not started.*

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

### Answer

Not yet.

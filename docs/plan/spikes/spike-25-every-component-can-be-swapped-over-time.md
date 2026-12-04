# Spike 25: Every component can be swapped over time

Design note: [design/spikes/spike-25-every-component-can-be-swapped-over-time.md](../../design/spikes/spike-25-every-component-can-be-swapped-over-time.md)

*✅ Answered (2026-12-03): the user accepted the recommendations; logged as Features 86 to 89, with the library holding part identity, roles, the made-up computer's counts and swaps, and the demo's switch.*

**Question (2026-12-03):** like Bluetooth devices ([Feature 85](../features/feature-85-previously-seen-bluetooth-devices-and-their-history.md)), almost every part of a computer can be upgraded or swapped over its life: a drive, the memory, a graphics card, a network adapter, a battery, even the processor or the whole board. How should Proccoli remember each part it has seen, keep its history apart from the part that replaced it, and show that history? The user asked for a dedicated analysis of the database design and of the GUI design.

**Unblocks:** Features for the identity of each kind, the history's format, and the pages that show parts no longer fitted; it reshapes [Feature 49](../features/feature-49-stable-device-identity.md) (stable device identity) and [Feature 53](../features/feature-53-a-history-per-machine-with-schema-migrations.md) (a history per machine, with migrations), and generalizes Feature 85. The demo and the tests must cover none, one and several of each kind, and the demo must switch between those three in every page (the user, 2026-12-03).

## Steps

| Step | Look at | How |
|---|---|---|
| I25.1 | What each kind can be told apart by, and what changes when it's swapped: drives (WWN, serial), memory (the modules' serials from SMBIOS, often root-only, or only the total), GPUs (PCI IDs, the board's serial, the slot), network adapters (the permanent MAC), batteries (manufacturer, model, serial, design capacity), processor (model, microcode), the board (DMI) | `/sys`, `udev`, `dmidecode`'s sources, on a few machines and the fixtures; a table in the design note: kind, identity, what's readable without root, fallback |
| I25.2 | The database design: the design note's *Database design* section | Options with a recommendation, a Mermaid ER diagram of the proposal, the migration from version 2, size and housekeeping with many parts over years |
| I25.3 | The GUI design: the design note's *GUI design* section | Options with a recommendation, sketches of where past parts appear, how a swap shows on a graph, what the sidebar does; checked against GNOME's HIG and the voice |
| I25.4 | Tests and the demo for none, one and several of each kind, and for a swap of each (the processor first): the design note's *Tests and the demo* section | Options for the demo's switch in every page (a menu, a global switch, command-line options), the fixtures per kind and count, what the library could provide |
| I25.5 | How this fits Features 49, 53 and 85: one plan, in which order | The *Answer*, with Features (or changes to those three) for the user to approve |

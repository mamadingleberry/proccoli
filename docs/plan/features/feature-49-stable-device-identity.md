# Feature 49: Stable device identity

Design note: [design/features/feature-49-stable-device-identity.md](../../design/features/feature-49-stable-device-identity.md)

*Cancelled (2026-12-03):* replaced by [Feature 87](feature-87-part-identity-for-each-kind.md) and [Feature 88](feature-88-parts-and-roles-in-the-history.md), from Spike 25: the history keeps parts and the places they fill, instead of renaming tables to hardware IDs. Was: a refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Large. **Depends on:** Feature 53 (a schema migration to rename history tables). **Helps:** The history's continuity; Feature 50 (GPUs without a PCI slot); Feature 17 (comparing machines).

**Why (what the survey found):**

- Device IDs come from names the kernel hands out at boot: `drive-{name}` (`devices/drive.py`: `drive-sda`, `drive-nvme0n1`), `net-{iface}` (`devices/network.py`), `gpu-{pci_slot}` (`gpu/controller.py`). Plug in a USB drive before booting and `sda` and `sdb` can swap.
- The history keys each device's tables on that ID (`device.tbl` = `d_<id>`, `DESIGN_DB.md`), so a swapped name writes one drive's readings into the other's history. The sidebar's order, minimised entries and graph types (`sidebar-order` and friends) are keyed on it too.
- GPUs are named by PCI slot everywhere (`GpuInfo.pci_slot`, `gpu-details-disabled`, the fdinfo match on `pdev`): an ARM GPU has no PCI slot (Feature 50).

**Goal:** Each device has a stable ID from what identifies the hardware itself: a drive's WWN or serial (`/sys/block/*/device/wwid`, `serial`, as `/dev/disk/by-id` does), a network interface's permanent MAC (or its name for virtual ones), a GPU's bus-neutral ID (PCI slot, or platform device name). The kernel name stays a display detail. Old IDs in the history and settings are mapped once.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F49.1 | `devices/identity.py`: `stable_id(kind, sysfs)` per kind, falling back to today's ID when nothing stable exists | Fixtures: two drives swapped between boots keep their IDs; a virtual interface keeps its name |
| F49.2 | Discoverers use it; `DeviceInfo` keeps the kernel name for display | The discovery tests for every kind |
| F49.3 | History: a migration that renames `d_<old>` tables to the new IDs, matched by `device_info` properties (serial, model) | A fixture database from today's schema, migrated; readings still read |
| F49.4 | Settings: the sidebar keys and `gpu-details-disabled` rewritten from old to new IDs once | Settings test with old IDs |

**Risks and open points:**

- Matching old history to new IDs is a guess when a device recorded no serial; such tables keep their old ID and stop growing.
- Some USB enclosures report the same serial for every disk; the ID then adds the port path.

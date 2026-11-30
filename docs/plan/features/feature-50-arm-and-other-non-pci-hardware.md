# Feature 50: ARM and other non-PCI hardware

Design note: [design/features/feature-50-arm-and-other-non-pci-hardware.md](../../design/features/feature-50-arm-and-other-non-pci-hardware.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Also asked for (2026-11-28):** "ARM support, primarily Raspberry Pi devices and OS". **Settled (2026-11-30):** the Raspberry Pi 5 first; Raspberry Pi OS based on Debian 13 and Ubuntu 24.04 for Raspberry Pi; *expected to work*, proven by fixtures captured on a Pi 5 and an arm64 CI run, not tested on a board of ours. (The Raspberry Pi OS based on Debian 12 has GTK 4.8 and libadwaita 1.2, below the floor.)

**Size:** Large. **Depends on:** Feature 49 (GPU IDs without a PCI slot). **Helps:** Running Proccoli on ARM machines (Raspberry Pi, Rockchip boards, Snapdragon laptops) and the headless recorder there.

**Why (what the survey found):**

- GPUs are found only through PCI: `gpu/info.py`'s `discover_gpus` reads `/sys/class/drm/cardN/device/vendor` and skips a card without one. ARM GPUs are platform devices with no PCI vendor file (`v3d` on a Raspberry Pi, `panfrost` and `panthor` on Mali, `msm` on Adreno, `etnaviv`, Apple's `asahi`), so they never appear. `GpuVendor` knows only Intel, AMD and NVIDIA by PCI vendor ID.
- GPU names come from `pci.ids` (`core/pciids.py`); ARM GPUs need the devicetree's `compatible` string and a small table of names instead.
- The processor's frequency is one average over every core (`devices/cpu.py`, `scaling_cur_freq` of each thread, summed and divided). On ARM's big.LITTLE chips the clusters run at very different speeds, so the average describes no core; cpufreq *policies* group them.
- The processor's name comes from `/proc/cpuinfo`'s `model name`, `Model` or `Hardware` (`cpu_model`); 64-bit ARM kernels often print none of these, only implementer and part numbers, so it shows "Processor". The board's name is in the devicetree (`/proc/device-tree/model`).
- Memory module details come from `dmidecode` through the root helper; most ARM boards have no DMI tables.
- All fixtures are x86 (`tests/fixtures/`: `alderlake-laptop`, `renoir-apu`, `nvidia`, `pci`, `minimal`), so nothing tests an ARM machine's `/sys`.

**Goal:** Proccoli runs well on ARM: GPUs found by DRM driver whatever their bus, with names from the devicetree; the processor named from the devicetree or a table of ARM cores; frequency per cluster; temperatures from `thermal_zone` when there's no hwmon chip; memory properties left out where there's no DMI. Hardware facts are read through a `Platform` description so x86 and ARM differences live in one place.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F50.1 | Fixtures captured with `tests/fixtures/capture.sh` on a Raspberry Pi 5 (other boards, such as Rockchip RK3588 or Snapdragon X, only if fixtures turn up) | The fixtures load; today's code on them shows what's missing (the baseline) |
| F50.2 | `gpu/info.py`: discovery by DRM driver for any bus; `GpuInfo.bus_id` (PCI slot or platform device name) instead of `pci_slot`; names from the devicetree `compatible` and a table | The ARM fixtures' GPUs appear with names; the x86 fixtures unchanged |
| F50.3 | `gpu/generic_drm.py` and `gpu/fdinfo.py`: busy time and memory from fdinfo for platform GPUs (`drm-pdev` holds the platform name) | fdinfo fixtures from `v3d` and `panthor` |
| F50.4 | `devices/cpu.py`: the name from the devicetree or an implementer/part table; frequency per cpufreq policy (a value per cluster, the fastest for the summary) | big.LITTLE fixture: two clusters with their own frequencies |
| F50.5 | Temperatures: `thermal_zone` types (`cpu-thermal`, `soc-thermal`) when no hwmon chip matches | ARM fixture's temperature found |
| F50.6 | An arm64 CI job running `make check`, and the platform floor for arm64 in the docs: Raspberry Pi 5 with Raspberry Pi OS (Debian 13) or Ubuntu 24.04, expected to work | `make check` passes on arm64 |

**Risks and open points:**

- Each ARM GPU driver reports fdinfo a little differently; some report nothing.
- Without hardware at hand, fixtures have to come from users; the capture script must be easy to run and safe to share.

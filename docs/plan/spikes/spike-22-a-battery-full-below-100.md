# Spike 22: A battery full below 100%

Design note: [design/spikes/spike-22-a-battery-full-below-100.md](../../design/spikes/spike-22-a-battery-full-below-100.md)

*💡 Not started.*

**Question (2026-12-03):** a laptop on its charger often stops charging below 100% to make the battery last longer (a charge limit, a conservation mode, or the firmware's own rule). The user asked: how should the charts, the sidebar's first, show a battery that's as full as it will get, so 100% on the chart means *full*, not only 100% charge?

**Unblocks:** a Feature for the sidebar entry, the *Battery* page and its history, if the answer is to change them.

## Steps

| Step | Look at | How |
|---|---|---|
| I22.1 | What the kernel says about a held charge: `status` (`Not charging`, `Full`), `charge_control_end_threshold` and `start_threshold`, `charge_types` / `charge_behaviour`, vendor files (Lenovo's `conservation_mode`, ASUS, Dell, ThinkPad), the charger's `online` | Read the kernel's power-supply documentation and this machine's `/sys`; fixtures for the cases |
| I22.2 | What GNOME (Settings' Power page, UPower's charge-threshold support) and other monitors show in the same state | Their docs and source |
| I22.3 | How Proccoli draws it now: the battery reader, the sidebar meter and chart, the page, the history and exports | Read the code |
| I22.4 | The options: scale to the limit, mark the limit on the chart, a *Full* label, or leave the number alone | The design note's *Options*, with a recommendation for the user |

# Spike 22: A battery full below 100%

Plan: [plan/spikes/spike-22-a-battery-full-below-100.md](../../plan/spikes/spike-22-a-battery-full-below-100.md)

*💡 Not started.*

## Looked at

- *Default: nothing yet.*

## Findings

First seen on the maintainer's Lenovo laptop (2026-12-03): the charger
online (`ADP0/online` 1), `BAT0/capacity` 96, `status` `Not charging`,
`charge_types` `[Fast] Standard Long_Life`, `conservation_mode` 0, and
no `charge_control_end_threshold`. So the battery is held below 100%
even with no limit set: a chart can't find *full* from a threshold
alone. Proccoli now shows 96% (`devices/battery.py` reads `capacity`
as the usage).

## Options

- *Default: none yet.*

## Answer

- *Default: not answered.*

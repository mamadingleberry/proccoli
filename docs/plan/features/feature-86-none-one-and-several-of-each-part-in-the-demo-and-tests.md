# Feature 86: None, one and several of each part in the demo and tests

Design note: [design/features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md](../../design/features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md)

*Not started.*

**Asked for (2026-12-03):** from [Spike 25](../../plan/spikes/spike-25-every-component-can-be-swapped-over-time.md), whose recommendations the user accepted.

**Goal:** the made-up computer has none, one or several of each kind of part and swaps them at set times; every page is tested with each count and a swap; the demo switches between them on every page.

**Decided:**
- 2026-12-03: Spike 25's recommendations; part identity, roles and swaps, the made-up computer's counts and swaps, and the demo's switch go in `mamadingleberry-app` first (the user).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F86.1 | In the library (`mamadingleberry-app`): `mockdata.tree.Machine` takes a count per kind (sockets, memory modules, drives, graphics cards, network adapters, batteries, Bluetooth adapters and devices) and a list of swaps with times | the library's tests: each count's `/sys` and `/proc`; a swap changes the identity files at its time |
| F86.2 | In the library: a *Demo* header button with *None*, *One*, *Several* and *Swap Part*, applied live, and `--demo-count kind=n` for its demo | the library's UI smoke tests |
| F86.3 | Proccoli's `DemoRoot` built on the library's machine; `--demo-count`; the demo's history with a swap of each kind | `test_demo_machine.py`: each kind at 0, 1 and 3 |
| F86.4 | The test matrix: every kind × none, one and several on its page, the sidebar group, the Overview, Lightweight Mode and `--watch`; *None* for the processor and memory as *can't read it* | parametrized smoke tests |
| F86.5 | Every page's *Demo* button in `--demo`; the screenshots: a none and a several scene per kind | UI smoke tests; screenshots |
| F86.6 | The user guide's demo section; the design notes | `make check` |

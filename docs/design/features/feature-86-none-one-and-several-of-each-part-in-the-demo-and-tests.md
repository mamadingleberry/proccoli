# Feature 86: None, one and several of each part in the demo and tests

Plan: [plan/features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md](../../plan/features/feature-86-none-one-and-several-of-each-part-in-the-demo-and-tests.md)

*Not started.*

### Context

[Spike 25](../spikes/spike-25-every-component-can-be-swapped-over-time.md) found that Proccoli keys devices on kernel names, so a swapped part continues its predecessor's history. Its answer, accepted by the user on 2026-12-03, splits the work into four Features (86 to 89) and rebuilds [Feature 85](feature-85-previously-seen-bluetooth-devices-and-their-history.md) on them. This one: the made-up computer has none, one or several of each kind of part and swaps them at set times; every page is tested with each count and a swap; the demo switches between them on every page.

### Design

As the Spike's *Answer* says (its tables, diagrams and options are there, not repeated here). What the library gets is built and tested there first, and Proccoli imports it.

### Decision

The user, 2026-12-03: Spike 25's recommendations, with the library holding the shared pieces.

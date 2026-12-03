# Feature 87: Part identity for each kind

Design note: [design/features/feature-87-part-identity-for-each-kind.md](../../design/features/feature-87-part-identity-for-each-kind.md)

*Not started.*

**Asked for (2026-12-03):** from [Spike 25](../../plan/spikes/spike-25-every-component-can-be-swapped-over-time.md), whose recommendations the user accepted.

**Goal:** each reader reports what identifies its part (hashed) and its model: processor, memory modules, drives, graphics cards, network adapters, batteries, Bluetooth; replaces Feature 49.

**Decided:**
- 2026-12-03: Spike 25's recommendations; part identity, roles and swaps, the made-up computer's counts and swaps, and the demo's switch go in `mamadingleberry-app` first (the user).

## Steps

| Step | Create / change | Test |
|---|---|---|
| F87.1 | In the library: a keyed hash for identities (from Proccoli's `DeviceKeys`), and the identity fields on its device description | the library's tests: the same fields give the same key; no serial in the output |
| F87.2 | Each reader reports identity and model: `/proc/cpuinfo`; udev's `MEMORY_DEVICE_*`; WWN and serials; PCI IDs; the permanent MAC; the battery's serial and design capacity | per-reader tests with fixtures, each with its fallback |
| F87.3 | Serials shown live in *Technical Details*, never written | `test_static`: no serial reaches the history or an export |
| F87.4 | The protocol carries identity and model | `test_protocol.py` |

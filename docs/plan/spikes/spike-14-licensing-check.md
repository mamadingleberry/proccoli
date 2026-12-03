# Spike 14: Licensing check

Design note: [design/spikes/spike-14-licensing-check.md](../../design/spikes/spike-14-licensing-check.md)

*✅ Answered: nothing to fix.*

**Question (2026-12-02):** does everything Proccoli uses or copies since v1.5.0 still allow its license (0BSD)? The release check asks for one before Release 1.6.0 (`licensing.at_release`).

**Unblocks:** Release 1.6.0.

## Steps

| Step | Look at | How |
|---|---|---|
| L14.1 ✅ | The project's own license declarations | `check_license.py`: `LICENSE`, the metainfo, the README |
| L14.2 ✅ | What's new since v1.5.0: BlueZ, the kernel's Bluetooth sockets, the README installed with the guide | `check_license.py` (no manifest: copied folders only), then by hand |

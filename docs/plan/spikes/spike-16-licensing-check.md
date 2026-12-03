# Spike 16: Licensing check

Design note: [design/spikes/spike-16-licensing-check.md](../../design/spikes/spike-16-licensing-check.md)

*✅ Answered: nothing to fix.*

**Question (2026-12-02):** does everything Proccoli uses or copies since v1.6.0 still allow its license (0BSD)? The release check asks for one before Release 1.7.0 (`licensing.at_release`).

**Unblocks:** Release 1.7.0.

## Steps

| Step | Look at | How |
|---|---|---|
| L16.1 ✅ | The project's own license declarations | `check_license.py`: `LICENSE`, the metainfo, the README |
| L16.2 ✅ | What's new since v1.6.0: the Bluetooth device entries | `check_license.py` (no manifest: copied folders only), then the diff by hand |

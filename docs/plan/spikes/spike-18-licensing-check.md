# Spike 18: Licensing check

Design note: [design/spikes/spike-18-licensing-check.md](../../design/spikes/spike-18-licensing-check.md)

*✅ Answered: nothing to fix.*

**Question (2026-12-02):** does everything Proccoli uses or copies since v1.7.0 still allow its license (0BSD)? The release check asks for one before Release 1.7.1 (`licensing.at_release`).

**Unblocks:** Release 1.7.1.

## Steps

| Step | Look at | How |
|---|---|---|
| L18.1 ✅ | The project's own license declarations | `check_license.py`: `LICENSE`, the metainfo, the README |
| L18.2 ✅ | What's new since v1.7.0 | The diff by hand |

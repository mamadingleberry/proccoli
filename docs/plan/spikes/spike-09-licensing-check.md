# Spike 9: Licensing check

Design note: [design/spikes/spike-09-licensing-check.md](../../design/spikes/spike-09-licensing-check.md)

*✅ Answered: nothing to fix.*

**Question (2026-11-30):** does everything Proccoli uses or copies allow its license (0BSD), and is that license declared the same way everywhere? The first licensing check: 112 items finished and none had been done.

**Unblocks:** Release 1.5.0 (`licensing.at_release`).

## Steps

| Step | Look at | How |
|---|---|---|
| L9.1 | The project's own license declarations | `check_license.py`: `LICENSE`, the metainfo, the README |
| L9.2 | Dependencies and copied code | `check_license.py` (no manifest: copied folders only), then the `.deb` packages' `Depends` and `Recommends` by hand |

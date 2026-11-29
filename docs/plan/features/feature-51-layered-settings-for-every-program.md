# Feature 51: Layered settings for every program

Design note: [design/features/feature-51-layered-settings-for-every-program.md](../../design/features/feature-51-layered-settings-for-every-program.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium. **Depends on:** Feature 25's `core/machine_config.py` (already built as step F25.2). **Helps:** Feature 25 (machine-wide settings), Feature 16 (the web server's few settings), headless and ARM machines.

**Why (what the survey found):**

- Every program reads its settings through GSettings (`core/settings.py`). Without the installed schema and dconf (a headless server, a minimal ARM image), settings fall back to memory with a warning and are lost on restart (`Settings.load`, source 3).
- Feature 25's machine recorder takes its settings from `/etc/proccoli/recorder.conf` (`core/machine_config.py`), a second, separate way in; Preferences then has to show some values read-only.
- Which keys each program reads isn't written down: the recorder follows a profile (`metrics_settings`, `Profile.metrics()`), the window all keys, `--watch` a few.

**Goal:** One `Settings` with layered stores, highest first: the machine file (read-only), the person's dconf, the schema's defaults. Each program states the keys it reads. A key set by the machine file shows as fixed in Preferences, the way Lightweight Mode's are today.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F51.1 | `core/settings.py`: a `LayeredStore` over stores (machine file, dconf, defaults); `Settings.is_fixed(key)` says which layer set it | Unit: a key in the machine file wins and is fixed; one not in it comes from dconf |
| F51.2 | A key-file store for headless machines without dconf (`$XDG_CONFIG_HOME/proccoli/settings.conf`) | Settings persist across a restart with no dconf |
| F51.3 | Each program declares its keys (`recorder`, `watch`, `web`, `gui`) | `tests/test_static.py`: a program reads only keys it declares |
| F51.4 | Preferences shows fixed keys with the padlock (as Lightweight Mode does) | UI smoke test with a machine file |

**Risks and open points:**

- GSettings' change notifications have to keep working through the layers (dconf tells the recorder of changes today).

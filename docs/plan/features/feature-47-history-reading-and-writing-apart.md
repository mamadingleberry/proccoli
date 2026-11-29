# Feature 47: History reading and writing apart

Design note: [design/features/feature-47-history-reading-and-writing-apart.md](../../design/features/feature-47-history-reading-and-writing-apart.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium. **Depends on:** nothing. **Helps:** Features 16 (`/api/history`), 17 (`proccoli --history --json`), 25 (readers without write access), 48.

**Why (what the survey found):**

- `core/history_store.py`'s `HistoryStore` (about 590 lines) is both the recorder's writer (buffered commits, roll-ups, housekeeping, importing old statistics, the `HistoryLock`) and the window's reader (graph backfill, exports), chosen by flags: `read_only`, `graphs=False`, `lock=None`, `import_dir=None`.
- The window still has a writer mode, used only when it reads devices itself (tests, and the comment in `app.py`: "a window reading devices itself (tests) writes when it holds the lock"), with a take-over path (`_take_over`) for when the writer stops. Since Feature 19 the recorder is the only writer of real data.
- The Web GUI and Feature 17's `--history --json` need history reads with no device signals and no GObject. Feature 25's readers may only hold an unchanging snapshot (`HistoryDb.immutable`) that must be opened again when the recorder starts.

**Goal:** Two classes over `HistoryDb`: `HistoryWriter` (the recorder only: lock, commits, roll-ups, retention, import) and `HistoryReader` (everyone else: buckets for a range, the "not running" spans, device info, size; opened again when it's a snapshot and a writer starts). No take-over in the window.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F47.1 | `core/history_reader.py`: `HistoryReader` (no GObject): range queries and spans moved out of `HistoryStore` | The read tests moved over; a reader of a snapshot reopens when the file's writer starts |
| F47.2 | `core/history_writer.py`: `HistoryWriter` for the recorder | The write, roll-up, retention and import tests moved over |
| F47.3 | The window uses `HistoryReader` only; the take-over path goes | Window tests that relied on writing use a recorder (Feature 48) or a written fixture database |
| F47.4 | Exports (`history_export.py`) and `--history --json` on `HistoryReader` | Export tests unchanged |

**Risks and open points:**

- Tests that drive a window with local devices and expect history to be written need a fixture database or Feature 48's recorder.

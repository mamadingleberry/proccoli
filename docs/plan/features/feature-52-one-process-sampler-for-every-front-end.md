# Feature 52: One process sampler for every front end

Design note: [design/features/feature-52-one-process-sampler-for-every-front-end.md](../../design/features/feature-52-one-process-sampler-for-every-front-end.md)

*Open.* A refactor proposed on 2026-11-29 from a survey of the code; not scheduled, nothing built.

**Asked for (2026-11-29):** "Look for opportunities for medium to larger scale refactors. Keep in mind all the major aspects (proccoli (--watch and other options), the future Web GUI, database design, and proccoli-gui) and keep in mind future potential expansion to ARM machines. Document any and all refactors as new Features, do not implement any at this time."

**Size:** Medium. **Depends on:** nothing (Feature 46 for the shared table model). **Helps:** Feature 16 (the busiest processes), `--watch`, Feature 25 (other users' processes as totals).

**Why (what the survey found):**

- Each front end scans `/proc` itself: the window (`ProcessMonitor`, built in `context.build_context()`), `--watch` (its own `ProcessMonitor` in `watch/terminal.py`), and the Web GUI's busiest processes would be a third. Several open at once scan `/proc` several times a tick.
- `ProcessMonitor` is a GObject that also merges each GPU's per-process use (`gpu_controllers=`), which `--watch` gets another way (`watch/client.py`'s `gpu_use`).
- The machine recorder can't read other users' command lines (Feature 25's answer: totals only); a window can read its own user's. What each sampler may show depends on who runs it.

**Goal:** A display-free `ProcessSampler` (plain Python, no GObject) that reads `/proc` through `SysRoot` and returns rows, with the GPU use merged from the protocol's readings; the window, `--watch` and the web server each wrap it. Optionally later, the recorder serves a process table on request so only one scan runs.

## Steps (draft)

| Step | Create / change | Test |
|---|---|---|
| F52.1 | `processes/sampler.py`: `ProcessSampler.sample() -> rows` from `ProcessMonitor`'s reading code | The existing process tests on the sampler, without GObject |
| F52.2 | GPU use merged from protocol readings (Feature 43) in one function used by all | `gpu_use` and the window's merge give the same numbers |
| F52.3 | `ProcessMonitor` (window) and `--watch` built on it | Their tests unchanged |
| F52.4 | Measure two front ends open at once; decide whether the recorder should serve processes | CPU use measured with `tests/ui/perf.py` |

**Risks and open points:**

- Serving processes from the recorder would let the window show the recorder's view, not its own user's; keep each front end scanning unless measurements say otherwise.

# Feature 66: Demo mode shows every page

Design note: [design/features/feature-66-demo-mode-shows-every-page.md](../../design/features/feature-66-demo-mode-shows-every-page.md)

*✅ Built; in Unreleased.*

**Goal:** `--demo` shows every page with made-up data, so the pictures
(and anyone trying Proccoli) see the Processor, Memory, drives, network,
battery, Apps and Processes too, not placeholders; and nothing real is
read or touched.

**Asked for (2026-11-30):** "I want new screenshots and updates to any/all
necessary markdown docs. If new markdown user guide docs are necessary
because a file gets too long, do so so long as the documentation
grain-level makes sense. Always use light and dark mode screenshots to
showcase ALL functionality (always show both). Use color blind palettes
in all examples [...] I want focus on ALL functionality, including
high-level differences for lightweight mode."

## Steps

| Step | Create / change | Test |
|---|---|---|
| F66.1 | `devices/demo_machine.py`: `DemoRoot`, a `SysRoot` in memory, its files computed from a clock (`/proc/stat`, `cpuinfo`, `meminfo`, `uptime`, 13 processes with `stat`, `status`, `io`, `cmdline`, `cgroup`; CPU frequencies and a `k10temp` sensor; two drives; Wi-Fi and Ethernet; a battery). Counters are exact integrals of smooth loads, so they never run backwards | `tests/test_demo_machine.py`: files and folders; counters only grow and readings move; `busy_integral` is monotonic; every real reader reads it |
| F66.2 | `demo_system()`: made-up users (`root`, `you`) and apps (name, symbolic icon), the demo's clock tick; every process action raises `PermissionError` (a made-up PID may be real) | `DemoSystemTest` |
| F66.3 | `build_context(demo=True)`: `DemoRoot`, `demo_system()`, no helper, the real readers (`demo_discoverers`) beside the demo device and GPUs, a `ProcessMonitor`; `demo_computer=False` keeps the old small demo for tests about the demo GPUs; `make_context(demo_computer=...)` | `test_demo_reads_nothing_real` (`tests/test_context.py`); `tests/test_ui_demo.py`: every page real, Apps and Processes filled |

## Found while doing it

- The demo GPUs' clients (gnome-shell 2190, firefox 4410, ffmpeg 9120)
  are processes of the made-up computer, so their icons and the
  Processes tab's GPU column line up.

**Cost:** Features 66–68, done together (with planning and moving Feature 69): 45.5 min; 138 model calls; 132,776 output tokens, 235,798 new input tokens, 64,042,684 cached input tokens re-read; ~$17.35 at API prices.

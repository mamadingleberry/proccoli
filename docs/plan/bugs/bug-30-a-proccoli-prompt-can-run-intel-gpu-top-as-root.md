# Bug 30: A Proccoli password prompt can run intel_gpu_top as root with any arguments

Design note: [design/bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md](../../design/bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md)

*Fixed in v0.10.0.*

**Seen:** [Investigation 1](../investigations/investigation-01-security-root-sudo-and-privilege-escalation.md), finding S1. The user: "Fix the High and
Medium ones".

**Cause:** the polkit policy kept an action for `/usr/bin/intel_gpu_top`
itself (for helpers older than protocol 3), and the Intel backend fell back
to running it directly through pkexec. Any program the person runs could
call `pkexec /usr/bin/intel_gpu_top -o FILE …`: the prompt carried
Proccoli's message, and a password typed into it let that program write
files as root.

## Steps

| Step | Do | Test |
|---|---|---|
| B30.1 | Remove the `intel-gpu-top` action: every action runs the helper | `test_only_the_helper_runs_as_root` (`tests/test_packaging.py`) failed before, passes after |
| B30.2 | `IntelGpuTopBackend.start(elevate=True)` runs only the helper's `gpu-top`; without a helper that has it, it fails with *reinstall Proccoli* and runs nothing; `core.trust.find_trusted`, now unused, is removed | `test_an_older_helper_never_runs_it_as_root`, `test_no_helper_never_runs_it_as_root` (`tests/test_gpu.py`) failed before, pass after |

**Cost:** Bugs 30–32 fixed together: 7.8 min; 32 model calls; 30,953 output tokens, 609,345 new input tokens, 18,857,649 cached input tokens re-read; ~$7.44 at API prices (all three).

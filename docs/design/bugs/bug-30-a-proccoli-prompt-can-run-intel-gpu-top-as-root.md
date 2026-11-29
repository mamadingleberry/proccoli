# Bug 30: A Proccoli password prompt can run intel_gpu_top as root with any arguments

Plan: [plan/bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md](../../plan/bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md)

*Fixed in v0.10.0.*

**Cause:** an `org.freedesktop.policykit.exec.path` action for
`/usr/bin/intel_gpu_top` (any arguments, `auth_admin`), and a fallback in
`IntelGpuTopBackend.start` that used it. `intel_gpu_top -o` writes files,
so the action was a branded prompt for root file writes.

**Fix:** Proccoli's policy names only the helper, whose `gpu-top` runs
`intel_gpu_top` with fixed arguments. Elevated Intel details need that
helper (protocol 3 or later, shipped with every package since); a
mismatched install says to reinstall. Calling `pkexec intel_gpu_top`
still works the way it does for any program, with polkit's generic
prompt, not Proccoli's name.

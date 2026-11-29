# Bug 31: One password lets Proccoli act on any process for minutes, by bare PID too

Plan: [plan/bugs/bug-31-one-password-acts-on-any-process-for-minutes.md](../../plan/bugs/bug-31-one-password-acts-on-any-process-for-minutes.md)

*Fixed in v0.10.0.*

**Cause:** a kept polkit authorisation on actions that reach every process,
and `parse_target` accepting `PID` as well as `PID@STARTTIME`.

**Fix:** `signal`, `renice` and `affinity` ask every time; `dmidecode`,
`processes` and `gpu-top` (read-only, fixed arguments) still keep it.
The helper's `PROTOCOL` is 4: a target must be `PID@STARTTIME`, checked
through a pidfd. `PrivilegedHelper` answers *The process has exited*
without running pkexec when it has no start time.

**Trade-off:** a password for each action on someone else's process (your
own need none: the window acts on them directly).

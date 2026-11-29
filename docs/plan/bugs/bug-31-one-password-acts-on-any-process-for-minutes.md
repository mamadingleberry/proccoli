# Bug 31: One password lets Proccoli act on any process for minutes, by bare PID too

Design note: [design/bugs/bug-31-one-password-acts-on-any-process-for-minutes.md](../../design/bugs/bug-31-one-password-acts-on-any-process-for-minutes.md)

*Fixed in v0.10.0.*

**Seen:** [Investigation 1](../investigations/investigation-01-security-root-sudo-and-privilege-escalation.md), findings S2 and S3. The user: "Fix the
High and Medium ones".

**Cause:** the `signal`, `renice` and `affinity` actions were
`auth_admin_keep`: for about five minutes after one password the helper
would kill, stop or renice any process, root's included, without asking,
possibly for other programs in the session too. And the helper still took
bare PIDs, which can name a reused PID.

## Steps

| Step | Do | Test |
|---|---|---|
| B31.1 | The three actions on processes are `auth_admin` (ask every time); the read-only ones keep `auth_admin_keep` | `test_every_helper_subcommand_has_an_action` failed before, passes after |
| B31.2 | The helper (protocol 4) refuses bare PIDs | `ValidationTest`'s bare-PID cases (`tests/test_helper.py`) failed before, pass after; the other helper tests use `PID@STARTTIME` |
| B31.3 | The window never asks for the password for a process without a start time (it has exited) | `test_no_password_prompt_for_a_process_without_a_start_time` failed before, passes after |

**Cost:** Bugs 30–32 fixed together: 7.8 min; 32 model calls; 30,953 output tokens, 609,345 new input tokens, 18,857,649 cached input tokens re-read; ~$7.44 at API prices (all three).

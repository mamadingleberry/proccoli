# Investigation 1: Security: root, sudo and privilege escalation

Design note: [design/investigations/investigation-01-security-root-sudo-and-privilege-escalation.md](../../design/investigations/investigation-01-security-root-sudo-and-privilege-escalation.md)

*✅ Answered: fix the High and Medium findings (Bugs 30–32); the Low ones stay proposed.*

**Question (2026-11-29):** "Analyze security concerns (especially around
sudo, root user, and priv escalation). Use the updated claude skills to
log this as an investigation."

**Unblocks:** which fixes to make (Bugs and a Feature proposed in the
design note), and the security requirements for the Web UI
([Feature 16](../features/feature-16-a-web-gui-hosted-locally.md),
[Feature 17](../features/feature-17-the-web-gui-for-machines-on.md)).

## Steps

| Step | Look at | How |
|---|---|---|
| I1.1 | Everything that runs as root: `helper/proccoli_helper.py`, the polkit policy, `core/privileged.py`, `core/trust.py`, the GPU sources that elevate | Read the code; STRIDE per element (the `senior-security` skill) |
| I1.2 | `sudo` in the code and the docs | `grep`; the install paths in the README, the user guide and `packaging/` |
| I1.3 | The machine recorder: its unit, D-Bus policy, methods a group member can call, files | Read; `systemd-analyze security --offline=yes` on the staged unit |
| I1.4 | Secrets in the repository | The skill's `secret_scanner.py` over the repository |
| I1.5 | To verify on Ubuntu 24.04: whether a kept polkit authorisation (`auth_admin_keep`) is reusable by other processes of the session | Authorise once in the window, then run `pkexec /usr/libexec/proccoli/proccoli-helper renice <own pid> 5` from a terminal within five minutes: no prompt means it is |

**Cost:** 13.6 min; 17 model calls; 21,969 output tokens, 1,113,031 new input tokens, 8,382,758 cached input tokens re-read; ~$7.68 at API prices (the review; the fixes are in Bugs 30–32).

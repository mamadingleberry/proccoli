# Investigation 2: Security: a second review, beyond root

Design note: [design/investigations/investigation-02-security-a-second-review-beyond-root.md](../../design/investigations/investigation-02-security-a-second-review-beyond-root.md)

*✅ Answered: fix every finding (Bugs 33–34, Feature 58).*

**Question (2026-11-29):** "are all of the security issues fix? can you
reanalyze the code base for new ones?"

**Unblocks:** which of the new findings to fix, and whether to schedule
[Investigation 1](investigation-01-security-root-sudo-and-privilege-escalation.md)'s
Low findings (S5–S7).

## Steps

| Step | Look at | How |
|---|---|---|
| I2.1 | Investigation 1's fixes still in place; its open findings | `grep` the policy, helper, parser, bus policy and unit |
| I2.2 | Text from other people or devices (process names and command lines, drive models, Wi-Fi names, tool output) reaching widgets that read Pango markup | `grep` the libadwaita widgets given dynamic text; probe on libadwaita 1.5 which ones parse markup |
| I2.3 | Text reaching a terminal (`--watch`, the logs) | Read `watch/` |
| I2.4 | Session-bus surfaces other than the recorder: the GNOME Shell extension | Read `data/gnome-shell/extensions/` |
| I2.5 | Files written by another user and read by the window (the machine's history) | Read `core/history_db.py`'s open |

**Cost:** 4 min; 14 model calls; 19,447 output tokens, 639,637 new input tokens, 8,528,646 cached input tokens re-read; ~$7.21 at API prices (the review; the fixes are in Bugs 33–34 and Feature 58).

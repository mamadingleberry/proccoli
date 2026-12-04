# Files, privacy and recording for the whole machine

[User guide](../USER-GUIDE.md) › Files and privacy

## Files Proccoli keeps

- **Settings:** in your desktop's settings store (dconf), under
  `/io/github/mamadingleberry/Proccoli/`. To reset everything:
  `dconf reset -f /io/github/mamadingleberry/Proccoli/`
- **History:** `~/.local/state/proccoli/history.sqlite3`, readable only
  by you. Every reading Proccoli shows, with times in UTC: every reading
  for a day (*Keep Every Reading For*), then each minute's average,
  minimum and maximum for 30 days, then each hour's for as long as
  there's room. It also notes what each device is (its description and
  details) whenever that changes, so exports can say so. That's
  typically 40–50 MiB after a year and about 120 MiB after ten; it never
  grows past *Maximum Size* (512 MiB by default), dropping the oldest
  hours first. Turn it off, change the limits, or delete it in
  Preferences → *Recording*. Older versions of Proccoli kept CSV files in
  `~/.local/state/proccoli/stats/`; they're moved into the history the
  first time this version starts, and the folder is removed.
- **Background recording:** `proccoli` keeps its own log beside the
  window's, `~/.local/state/proccoli/proccoli.log`, with the same level
  and size limit, and `history.lock` there says which of the two is
  writing the history. Its systemd user unit is `proccoli.service`
  (`journalctl --user -u proccoli` shows its messages too). One recorder
  per user is enough: started again while one runs, `proccoli` says which
  process records and exits. If it stops for any reason other than
  `systemctl --user stop proccoli`, systemd starts it again within 10
  seconds.
- **The browser view's sign-in code:** `~/.local/state/proccoli/web-token`,
  readable only by you. Delete it to sign out every browser; Proccoli
  makes a new one the next time. Its systemd user units are
  `proccoli-web.socket` and `proccoli-web.service`.
- **Diagnostics log:** the window's is
  `~/.local/state/proccoli/proccoli-gui.log` (`proccoli.log` before
  0.5.0, which is now the recorder's), readable only by you. By default
  it records everything (*Everything (Debug)*), with times in UTC (for
  example `2026-11-23T21:41:25.154Z`). It's capped at 1 MiB by default,
  plus one older file. Set the level or size, or turn it off, in
  Preferences → *System* → *Diagnostics*.

## Privacy

- **Nothing leaves your computer.** Proccoli makes no network
  connections: no updates check, no statistics sent, no account. The
  browser view ([In a browser](browser.md)) answers only on this
  computer's own address, only to pages opened with its sign-in code,
  and only while it's in use.
- **What it records:** your devices' readings (usage, speeds,
  temperatures, power, memory) and what each device is (its model and
  details), and your Bluetooth devices' batteries by name, never their
  addresses. Not which apps or processes ran, not window titles, not
  file names.
- **Where, and for how long:** in `history.sqlite3`, readable only by
  you, for as long as *Files Proccoli keeps* above says, never past its
  size limit; Preferences → *Recording* turns it off or deletes it. The
  machine recorder keeps its history in `/var/lib/proccoli/`, readable
  only by root and the `proccoli` group.
- **Logs** stay in `~/.local/state/proccoli/`, readable only by you.
- **Exports** are readable only by you, never include your computer's name, and include network
  cards' hardware addresses only if you turn that on.
- **The About dialog's *Troubleshooting* text**, for a bug report, says
  which versions and graphics you have, never your name, your computer's
  name or your home folder.

## Recording for the whole machine

By default each person's own recorder keeps their own history while
they're logged in (or from boot, with *Start at Boot*). An administrator
can instead run one recorder for the whole machine, from boot, whoever
is logged in:

```sh
sudo systemctl enable --now proccoli-system.service
sudo adduser YOUR-NAME proccoli      # for each person who should see it; log in again
```

- **Who sees it:** members of the `proccoli` group. Their window,
  `proccoli --watch` and browser view show the machine's recorder and
  its history; the window fills the time before it started from their
  own history. Everyone else keeps their own recorder
  and history, as before.
- **Members' own recorders stand down** while the machine's runs; their
  history stays on disk. If the machine's recorder is stopped, start your
  own again with `systemctl --user start proccoli` (or log in again).
- **Settings:** `/etc/proccoli/recorder.conf` sets how often it reads
  (`update-interval`: `1-second` to `10-seconds`), the history's largest
  size (`history-max-size`, MiB) and how long every reading is kept
  (`history-detail-hours`). Restart it after a change:
  `sudo systemctl restart proccoli-system.service`. In the window,
  Preferences shows these grayed out with a padlock.
- **Files:** the history is `/var/lib/proccoli/history.sqlite3`,
  readable by the `proccoli` group only, and its log
  `/var/lib/proccoli/proccoli.log` (`journalctl -u proccoli-system` shows
  its messages too). It runs as the `proccoli` user with no extra rights:
  it sees other people's processes only as any user does.
- **Detailed Intel statistics** from the machine's recorder need it to be
  started by root: a member's own password doesn't hand it them.
- **Turning it off:** `sudo systemctl disable --now proccoli-system.service`.
  Each person's recorder starts again at their next log-in.

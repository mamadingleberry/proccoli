# Troubleshooting

[User guide](../USER-GUIDE.md) › Troubleshooting

## Reporting a problem

The logo → *About Proccoli* says what Proccoli does, its version and
where to find more. *Troubleshooting* there has the versions of Proccoli
and its libraries, your system and session, and which recorder the
window follows, ready to copy or save into a report (*Report an Issue*
opens the project's issues). It names nothing about you or your machine.
*What's New* lists this version's changes.

![About Proccoli](../screenshots/about-light.png)

![About Proccoli, Troubleshooting](../screenshots/about-troubleshooting-light.png)

## Common problems

- **"Proccoli Needs Reinstalling" or "Proccoli Couldn't Start":** the
  window says what went wrong. *Needs Reinstalling* means `proccoli` and
  `proccoli-gui` are from different builds: install both from the same
  build ([Updating](getting-started.md#updating)).
- **The browser page says *Locked*:** it was opened without its
  sign-in code (a bookmark, for example). Open it again from the main
  menu → *Open in Browser*, or with the address `proccoli --url` prints
  ([In a browser](browser.md)).
- **No Details tab on an Intel GPU:** install `intel-gpu-tools`.
- **No Details tab on an AMD GPU:** older AMD cards use the `radeon`
  driver, which doesn't publish these statistics; only cards using
  `amdgpu` get the tab. The GPU page's *Detailed Statistics* property
  says which applies.
- **NVIDIA details come from nvidia-smi, not nvidia-settings:**
  `nvidia-settings` can only read usage in an X11 session. In a Wayland
  session (Ubuntu's default) Proccoli uses `nvidia-smi` instead, and the
  *Details* tab says so. The open `nouveau` driver isn't supported by
  NVIDIA's tools.
- **A page says a device "isn't available":** Proccoli couldn't read it.
  The page says why; *Technical Details* has more (*Copy Details* copies
  it for a bug report), and *Try Again* tries once more.
- **"Show Detailed Statistics" or process actions do nothing:** make sure
  Proccoli is installed (not only run from the folder) and that `pkexec`
  is installed ([Administrator rights](devices.md#administrator-rights)).
- **The window stops getting readings:** a banner above the pages says
  so, with *Try Again*; `proccoli --status` and `proccoli --watch`'s
  *Logs* tab say why the recorder stopped ([In a terminal](terminal.md)).
- **The banner says to update Proccoli:** the window and the recorder
  come from different releases, and the recorder is from before v1.4.0.
  Install `proccoli` and `proccoli-gui` from the same release
  ([Updating](getting-started.md#updating)); `proccoli --watch` and the
  browser page then show readings again too.
- **Something looks wrong or the window stops responding:** check the
  log (Preferences → *System* → *Diagnostics* → *Open Folder*). If the
  window ever stops responding for more than a few seconds, Proccoli
  writes details of where it was stuck there.

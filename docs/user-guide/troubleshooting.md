# Troubleshooting

[User guide](../USER-GUIDE.md) › Troubleshooting

## Reporting a problem

The logo → *About Proccoli* says what Proccoli does, its version and
where to find more. *Troubleshooting* there has the versions of Proccoli
and its libraries, your system and session, and which recorder the
window follows, ready to copy or save into a report (*Report an Issue*
opens the project's issues). It names nothing about you or your machine.
*What's New* lists this version's changes.

| Light | Dark |
|---|---|
| ![About Proccoli (light)](../screenshots/about-light.png) | ![About Proccoli (dark)](../screenshots/about-dark.png) |
| ![About Proccoli, Troubleshooting (light)](../screenshots/about-troubleshooting-light.png) | ![About Proccoli, Troubleshooting (dark)](../screenshots/about-troubleshooting-dark.png) |

## Common problems

- **"Proccoli Needs Reinstalling" or "Proccoli Couldn't Start":** the
  window says what went wrong. *Needs Reinstalling* means `proccoli` and
  `proccoli-gui` are from different builds: install both from the same
  build ([Updating](getting-started.md#updating)).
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
- **Something looks wrong or the window stops responding:** check the
  log (Preferences → *System* → *Diagnostics* → *Open Folder*). If the
  window ever stops responding for more than a few seconds, Proccoli
  writes details of where it was stuck there.

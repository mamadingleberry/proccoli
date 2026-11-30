# Feature 60: About Proccoli says what it does now

Plan: [plan/features/feature-60-about-proccoli-says-what-it-does-now.md](../../plan/features/feature-60-about-proccoli-says-what-it-does-now.md)

*✅ Built; in v1.0.0.*

`Adw.AboutDialog` (libadwaita 1.5) shows what `ui/about_text.py` holds:

| Part | Content |
|---|---|
| Header | the icon, the name, **mamadingleberry** (the maintainer, as in the app ID and the repository), the version |
| What's New | this version's `<release>` description from the metainfo file: one text for software centres and the app |
| Details | what Proccoli does now; Website, User Guide, All Releases, Security Policy |
| Report an Issue | the repository's issues |
| Troubleshooting | Proccoli, Python, PyGObject, GTK, libadwaita and GLib versions; the OS (`/etc/os-release`) and kernel (`/proc`), both through `SysRoot`; the session and desktop; the mode (Full or Lightweight); which recorder the window follows. No user, host or home path. Saved as `proccoli-X.Y.Z-details.txt` |
| Credits | the maintainer; written with Claude, reviewed by the maintainer (as the README says) |
| Acknowledgements | Design (Resources), Graphics Statistics (intel_gpu_top_gui, IGT GPU Tools, NVIDIA's tools, amdgpu), Built On (GTK, libadwaita, PyGObject, GLib, SQLite, Cairo, Pango, systemd, D-Bus, polkit, NetworkManager, pci.ids, dmidecode), Chart Palettes (every palette Preferences offers), Color Blindness (the simulation the logo was checked with) |

### Decisions

- **The developer name:** the maintainer's handle replaces "The Proccoli
  contributors", which named nobody. `LICENSE`'s copyright line is left as
  it is: changing it is the maintainer's call.
- **Text out of the widget:** a display-free module, so the content is
  unit-tested, and a test fails when a new palette isn't acknowledged.
- **Release notes from the metainfo:** written once, for software centres
  and the app. A source checkout reads `data/`; an install,
  `share/metainfo/` beside its package.

# Bug 25: A mismatched install starts with no window, and stays running

Design note: [design/bugs/bug-25-a-mismatched-install-starts-with-no-window.md](../../design/bugs/bug-25-a-mismatched-install-starts-with-no-window.md)

*Fixed in v0.7.0.*

**Seen (2026-11-28):** "i installed the latest build on this machine and
the GUI is running but nothing appears to me, the user".

**Cause, two parts:**
1. **Same version, different builds.** A build of work in progress keeps
   the release's version (0.6.0). At 09:43 only `proccoli-gui` was
   reinstalled (`/var/log/dpkg.log`); apt saw nothing new in `proccoli`,
   which holds the settings schema and the core code. `proccoli-gui`'s
   `Depends: proccoli (= 0.6.0)` was satisfied by the older build. The new
   window asked for `sidebar-collapsed-meters` (Feature 36), which the old
   schema lacks: `KeyError` while building the sidebar.
2. **A failed window leaves an invisible app.** The exception in
   `Application.do_activate` was logged (`Runtime`'s hook), but the half
   built `MainWindow` stayed registered with the application, so the
   process kept running with nothing on screen; launching it again found
   that window and failed on its missing `sidebar`.

**Fix:**
1. Builds that aren't the tagged release get their own version:
   `0.6.0+dev.<UTC date and time>.<commit>` (sorts after 0.6.0, before
   0.6.1), so apt upgrades both packages together and the exact-version
   dependency keeps them matched.
2. If the window can't be built: destroy the half-built one, show a small
   window that says Proccoli couldn't start, where the log is, and the
   error's last line, with *Quit*; never an invisible process.
3. The settings schema check: the window compares the installed schema's
   keys with the ones it needs at start-up and says which package to
   reinstall, rather than failing deep inside.

| Step | Create / change | Test |
|---|---|---|
| B25.1 | `packaging/build-deb.sh`: a dev version unless HEAD is the tagged release and the tree is clean | Unit: the version for a tagged clean tree, a dirty tree, an untagged commit |
| B25.2 | `app.py`: a failed `MainWindow` is destroyed and a start-up error window shown | UI: a window factory that raises gives the error window, not a hidden app |
| B25.3 | Start-up schema check with a clear message | Unit: a missing key names it and the package |
| B25.4 | User guide (*Updating*, *Troubleshooting*) | – |

**Done:**

| Step | Done | Test |
|---|---|---|
| B25.1 | `packaging/deb_version.py`: the version for a build: `__version__` only for the tagged release from a clean tree, else `X.Y.Z+dev.<UTC time>.<commit>`; `PROCCOLI_DEB_VERSION` forces one; `build-deb.sh` uses it | `DebVersionTest`: the clean tagged release; a dirty tree, an untagged commit, an older tag; `dpkg --compare-versions` sorts it between 0.6.0 and 0.6.1; the package tests force the release version |
| B25.2 | `app.py`: `do_activate` catches a failed window, destroys every window left registered, and shows `ui/start_error.py`'s `StartErrorWindow` (*Quit*); launched again, it shows that window again; `window_factory` is injectable | `StartErrorWindowTest`: a factory that registers a window then raises leaves only the error window, also on a second launch |
| B25.3 | `start_error.explain`: a missing settings key says the packages are from different builds and how to reinstall both; anything else, the error and the log's path | `StartErrorTextTest` |
| B25.4 | README (*Install*: check out the release tag first), user guide (*Updating* without `--reinstall`; *Troubleshooting*) | `test_meta` |

**Cost:** 5 min; 10 model calls; 10,220 output tokens, 12,737 new input tokens, 8,131,376 cached input tokens re-read.

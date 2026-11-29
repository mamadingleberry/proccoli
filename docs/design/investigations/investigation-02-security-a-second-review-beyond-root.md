# Investigation 2: Security: a second review, beyond root

Plan: [plan/investigations/investigation-02-security-a-second-review-beyond-root.md](../../plan/investigations/investigation-02-security-a-second-review-beyond-root.md)

*✅ Answered: fix every finding (Bugs 33–34, Feature 58).*

[Investigation 1](investigation-01-security-root-sudo-and-privilege-escalation.md)
looked at root and privilege escalation. This one looks at what other
people, devices and programs can feed Proccoli.

## Looked at

- The code after [Bugs 30–32](../bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md):
  the `ui/` widgets given dynamic text, `watch/`, the Shell extension
  (`data/gnome-shell/extensions/`), `core/history_db.py`. Primary.
- A probe on this machine's libadwaita 1.5 (the platform floor): which
  widgets' text is parsed as markup. **Markup:** `PreferencesGroup` title
  and description, `ActionRow` title and subtitle, `StatusPage`
  description (and `Toast` titles, already escaped everywhere). **Plain:**
  `Banner` title, `WindowTitle`, plain `Gtk.Label`s (the sidebar, the
  Overview's cards, sections, graph titles). Measured, so reliable for 1.5.
- [Pango markup](https://docs.gtk.org/Pango/pango_markup.html) and
  [GtkLabel](https://docs.gtk.org/gtk4/class.Label.html) (links in markup
  are clickable and open their URI): authoritative.
- GNOME's restriction of window introspection to allow-listed callers
  ([org.gnome.Shell.Introspect](https://gitlab.gnome.org/GNOME/gnome-shell/-/blob/main/data/dbus-interfaces/org.gnome.Shell.Introspect.xml)):
  the interface definition; the access rule is in GNOME Shell's code, not
  verified here.
- [SQLite: defense against untrusted database files](https://www.sqlite.org/security.html)
  (`PRAGMA trusted_schema`): authoritative.

## Investigation 1, now

| # | Finding | Now |
|---|---|---|
| S1–S4 | High and Medium | **Fixed** ([Bugs 30](../bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md), [31](../bugs/bug-31-one-password-acts-on-any-process-for-minutes.md), [32](../bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)); checked still in place |
| S5 | The machine unit's sandbox (6.7 MEDIUM) | Open (Low) |
| S6 | Checksums and signed tags | Open (Low) |
| S7 | No limit on `Retry` and `Subscribe` from group members | Open (Low) |

## New findings

| # | Finding | Needs | Severity |
|---|---|---|---|
| N1 | **The *Switch To* Shell extension gives every program in the session the title of every window, and lets it raise any window.** It exports `List` and `Activate` on the session bus with no check of the caller. GNOME keeps window titles (browser tabs, documents, chats) from applications on purpose; while the extension is on, any program the person runs gets them. It's off until the person turns on *Switch To*. | Code running as the person, with *Switch To* on | Medium |
| N2 | **Other people's process names reach markup.** *Process Options* titles its group with the process's name (`PreferencesGroup(title=process.name)`). Any user names their processes, and a name taken from the command line has no length limit: markup can resize or hide the text, or show a clickable link that opens a URI, in the dialog where you change that process's priority. | Another local user | Low–Medium |
| N3 | **Device-supplied text reaches markup.** A drive's description is its vendor and model, which a USB device reports itself; it reaches the Preferences entry list (`ActionRow` subtitle) unescaped. Error pages put exception text in a `StatusPage` description. Short (about 24 characters for a drive), so mostly a visual nuisance. | A USB device, or a failing one | Low |
| N4 | **The window opens the machine's history, written by another user, with SQLite's defaults.** A compromised `proccoli` user could swap a device's table for a view; `PRAGMA trusted_schema=OFF` (and read-only, as now) limits what it could run. | The `proccoli` user compromised first | Low |
| N5 | **Kept read-only actions.** `dmidecode`, `processes` and `gpu-top` still keep the password for a few minutes; if polkit keys that by session (Investigation 1, I1.5), other programs in the session could read every process's I/O counters or run `intel_gpu_top` (fixed arguments) without a prompt meanwhile. Information only. | Code running as the person, within minutes of a password | Low |
| N6 | **Plain-text `--watch` and the logs pass device and tool text through unfiltered.** The full-screen view uses ncurses, which shows control characters as `^X`; `--plain` and the log files don't filter them (escape sequences would reach a terminal). Device names there are mostly Proccoli's own labels. Not tried. | A device or tool emitting control characters | Low |

### Checked and fine

Every `Toast` escapes its text; `InfoRow` escapes values (the process
details, Wi-Fi names, drive models in *Properties*); the sidebar, cards
and sections are plain labels; SQL table and column names are built from
sanitised IDs and quoted; ncurses filters control characters; no new
`sudo`, `pkexec` or shell use.

## Options

| Fix | For | Against |
|---|---|---|
| **N1:** the extension answers only the Proccoli window (the owner of the app's bus name), and `List` returns titles only when asked by it | Closes it for other programs | A program could own that bus name while Proccoli isn't running; a stronger check needs the caller's executable |
| **N1, alt.:** drop titles from `List` (Proccoli needs IDs, PIDs and app IDs) | Simple, nothing sensitive left | Raising windows stays open to the session |
| **N2 + N3:** escape all dynamic text given to markup widgets, and a static test that flags unescaped dynamic `title=`/`subtitle=`/`description=` on them | Closes the class | A static rule with a few allowed exceptions |
| **N4:** `PRAGMA trusted_schema=OFF` on every read-only open | One line | None |
| **N5:** `auth_admin` for `processes` too (it reveals every process) | Less to reuse | A password prompt each time the I/O columns turn on |
| **N6:** strip control characters from text printed in `--plain` and written to the logs | Closes it | Small |

## Recommendation

Fix **N1** (both options: no titles in `List`, and answer only the
window), **N2 + N3** with the static test, and **N4** now; they're
small. N5 and N6 can go with Investigation 1's S5–S7 into a hardening
feature.

## Answer

**Decided (2026-11-29):** "do the medium and low hardening items": all of
them. N1: [Bug 33](../bugs/bug-33-the-switch-to-extension-shares-window-titles.md); N2 and N3: [Bug 34](../bugs/bug-34-process-names-and-device-text-read-as-markup.md);
N4–N6 with Investigation 1's S5–S7: [Feature 58](../features/feature-58-hardening-and-verifiable-releases.md).

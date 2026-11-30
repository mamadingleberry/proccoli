# Voice

How Proccoli's text sounds, everywhere: the UI, the README, the docs, the
release notes and commit messages. CLAUDE.md imports this file. Who each
of those is for is in [AUDIENCE.md](AUDIENCE.md).

## Tone

Plain and friendly, like a helpful colleague: say what's true and stop.
No hype, no exclamation marks, no jokes in errors. Confident about what
Proccoli does, honest about what it can't do ("isn't available", "can't
read it"), and never alarming. The one playful touch is the name
(*Process + broccoli*).

## Sentences and words

- Short sentences, active voice, everyday words. Contractions are fine
  ("isn't", "can't", "you're").
- Say what a thing does for the reader, not how it was built: "keeps
  recording while the window is closed", not "a systemd user unit
  persists metrics".
- Name things the way the user sees them: *Processor*, *Memory*, *Drives*,
  *the recorder*. Technical words (`/proc`, D-Bus, systemd, polkit) only
  where the reader needs them: the terminal page, *Technical Details*, the
  design docs.
- Numbers with their units and the user's chosen units ("4.4 GB", "3 min").
- Prefer: *app*, *process*, *recorder*, *history*, *reading*, *drive*,
  *graphics card*, *administrator rights*, *turn on / off*, *startup*.
- Avoid: *daemon*, *collector* (it's the recorder), *data points*,
  *utilize*, *leverage*, *simply*, *just*, *please* in errors, *seamless*,
  *powerful*, *blazing*.

## Spelling and capitalisation

- American spelling everywhere, code included: color, gray, behavior,
  favorite, license, startup. `tests/test_static.py` checks the common
  British ones in the code.
- In the app, GNOME's HIG: **title case** for headings, buttons, page,
  group and row titles and dialog headings (*Delete History?*, *Try
  Again*, *No Devices Yet*); **sentence case** for descriptions,
  subtitles, check boxes and tooltips.
- In the docs, sentence case for headings ("Recording for the whole
  machine").

## In the app

- **Errors** say what happened and what to do next, naming Proccoli as
  the one who couldn't: "Proccoli couldn't show this device", then *Try
  Again* or *Technical Details*. Never a bare exception or code.
- **Empty states** say why they're empty, briefly: *No Data*, *No Devices
  Yet*, *Waiting for data…*.
- **Confirmations** ask a question as their heading (*Record from Boot?*)
  and say what will happen in the body ("Every reading kept so far is
  removed.").
- **Buttons** are verbs (*Export…*, *Restart Now*, *Not Now*); an
  ellipsis when the button opens a dialog.
- **Subtitles** finish the title's thought in one line ("Also records
  before you log in and after you log out").
- Never a planning reference (feature, bug or milestone numbers) in
  anything a user sees.

## In the docs and release notes

- The README and the user guide speak to the reader as "you", and name
  the app's own words in italics (*Lightweight Mode*, *Export
  Statistics*). No class names, design references or milestones.
- Design docs and plan files are for contributors: they may name
  modules, classes and settings keys, and cite the Feature or Bug that
  brought a behavior.
- Release notes lead with what a user notices, one paragraph in users'
  words, then *New* and *Fixed* lists with the app's names in bold.
- Commit subjects are imperative and say what changed ("Add F2 for
  Preferences"); the body says why.

## Examples

- Do: "Proccoli wasn't running for 3 min"
  Don't: "No data was recorded during this interval due to the absence
  of a collector process"
- Do: "Can't read it: only root and members of the proccoli group can."
  Don't: "Error: sqlite3.OperationalError: unable to open database file"
- Do: *No Devices Yet*
  Don't: "No devices yet!" or "Device list is empty"
- Do: "Lightweight Mode shows its value grayed out."
  Don't: "In Lightweight Mode the setting is rendered insensitive."
- Do: "Exports are readable only by you."
  Don't: "Export files are created with mode 0600."

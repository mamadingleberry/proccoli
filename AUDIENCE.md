# Audience

Who reads what Proccoli writes. CLAUDE.md imports this file, so every
session writes for these readers.

## Users: the README and the app's own text

People using a GNOME desktop on Linux (Ubuntu 24.04 most of all, also
Debian and other recent distributions) who want to see what their
computer is doing: which app is slowing it down, how hot the graphics
card runs, what happened overnight. Some are gamers or people with an
old laptop; few are system administrators.

- **They know:** installing a `.deb` with the Software app or `apt`,
  opening Preferences, what a processor, memory and a graphics card are,
  and that some things need their password.
- **They don't know (and needn't):** systemd, `/proc`, D-Bus, polkit,
  SQLite, how the recorder and the window talk.
- **They come to the README** to decide whether to try Proccoli and how
  to install it; to the user guide to find what a page, preference or
  option does, or what to do when something's wrong. Both answer in
  their words, with pictures from the demo.

## Contributors: `docs/`, code comments, commit messages

The maintainer, other developers, and Claude sessions working in this
repository.

- **They know:** Python, GTK 4 and libadwaita, Linux internals (`/proc`,
  `/sys`, systemd, D-Bus, polkit), git.
- **Each document must still explain:** why Proccoli is built as it is
  (the recorder and window split, the seams, the decisions and their
  trade-offs), where things live, and what a change must keep true (the
  tests that enforce it). Design notes say how it works now; plan files
  hold the history.
- Code comments say what the code does and why, never planning history.

## Release notes and GitHub pages

People deciding whether to upgrade, and people finding the project for
the first time. Lead with what they'll notice; say plainly what was
fixed, security fixes included; link the user guide rather than
repeating it.

## Not the audience

- Server administrators monitoring headless machines or fleets
  (Proccoli is a desktop app; there's no remote access yet).
- Phone and tablet users.
- Users of other desktops (KDE, Xfce): Proccoli may run there, but
  its text and layout follow GNOME.

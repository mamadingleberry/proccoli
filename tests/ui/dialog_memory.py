"""Does a dialog give its memory back when it closes? Opens and closes one
of Proccoli's dialogs many times in a real window, with made-up demo
devices and in-memory settings (nothing of yours is read or changed),
then reports what is left. Preferences is also walked through: each
sidebar entry's page is opened and left twice per open.

    python3 tests/ui/dialog_memory.py [preferences|shortcuts|about] [TIMES]

Memory grows over the first few dozen opens while GTK and libadwaita
fill their caches, then levels off: use 100 opens or more, and read the
last stretch's rate, not the average.

It needs a display that draws (your desktop): the headless one never
finishes closing a libadwaita dialog, which it reports instead of a
false leak. A window appears for as long as the run takes.
"""

from __future__ import annotations

import argparse
import gc
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
sys.path.insert(0, os.path.join(HERE, ".."))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib  # noqa: E402

from proccoli.app import Application  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402

CLOSE_WAIT_S = 5.0


def pump(seconds: float, until=lambda: False) -> bool:
    context = GLib.MainContext.default()
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        while context.pending():
            context.iteration(False)
        if until():
            return True
        time.sleep(0.01)
    return until()


def rss_mib() -> float:
    with open("/proc/self/status") as f:
        kib = next(int(line.split()[1]) for line in f if line.startswith("VmRSS"))
    return kib / 1024


def live(cls) -> int:
    gc.collect()
    return sum(1 for o in gc.get_objects() if isinstance(o, cls))


def own_widgets() -> int:
    """Live widgets of Proccoli's own classes (the range editor, entry
    pages...): one left per open is a leak even when the dialog is freed."""
    from gi.repository import Gtk
    gc.collect()
    return sum(1 for o in gc.get_objects()
               if isinstance(o, Gtk.Widget) and type(o).__module__.startswith("proccoli"))


def walk(dialog) -> None:
    """Into each sidebar entry's page and back, twice."""
    for _ in range(2):
        for page_id in list(getattr(dialog, "entry_rows", ())):
            dialog.open_entry(page_id)
            pump(0.05)
            dialog.pop_subpage()
            pump(0.05)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dialog", nargs="?", default="preferences",
                        choices=("preferences", "shortcuts", "about"))
    parser.add_argument("times", nargs="?", type=int, default=30)
    args = parser.parse_args(argv)

    from helpers import make_context
    settings = Settings.for_tests()

    class Probe:                      # make_context wants a test case for cleanups
        def addCleanup(self, *a, **k):
            pass

    log = os.path.join(tempfile.mkdtemp(), "proccoli-gui.log")
    app = Application(argparse.Namespace(demo=True, debug=False),
                      context_factory=lambda s, d: make_context(Probe(), demo=True,
                                                                settings=settings),
                      log_file=log)
    app.set_flags(app.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)
    app.register(None)
    app.activate()
    pump(1.0)
    store = settings._store

    def cycle() -> bool:
        app.activate_action(args.dialog, None)
        pump(0.3)
        dialog = app._open_dialogs.get(args.dialog)
        if dialog is None:
            return False
        walk(dialog)
        dialog.close()
        return pump(CLOSE_WAIT_S, lambda: args.dialog not in app._open_dialogs)

    cls = Adw.Dialog
    step = max(args.times // 5, 1)
    marks = []                       # (opens, RSS) along the way
    for n in range(args.times + 1):
        if not cycle():
            print("this display never finished closing a dialog: run it on a desktop, "
                  "not the headless display")
            return 2
        if n == 0:                       # the first build fills caches: measure after it
            before = (len(store.handlers), live(cls), rss_mib(), own_widgets())
        if n % step == 0:
            marks.append((n, rss_mib()))
    pump(1.0)
    after = (len(store.handlers), live(cls), rss_mib(), own_widgets())
    print(f"{args.times} × open and close {args.dialog}:")
    print(f"  settings handlers {before[0]} → {after[0]}")
    print(f"  live dialogs      {before[1]} → {after[1]}")
    print(f"  Proccoli widgets  {before[3]} → {after[3]}")
    print(f"  memory (RSS)      {before[2]:.0f} → {after[2]:.0f} MiB "
          f"({(after[2] - before[2]) / args.times:+.2f} MiB per open)")
    # GTK and libadwaita fill caches over the first few dozen opens; a
    # leak keeps growing at the same rate, a cache slows down and stops.
    print("  along the way     " + ", ".join(f"{n}: {mib:.0f}" for n, mib in marks))
    if len(marks) >= 2:
        (n0, m0), (n1, m1) = marks[-2], marks[-1]
        print(f"  last {n1 - n0} opens     {(m1 - m0) / (n1 - n0):+.2f} MiB per open")
    # A few widgets come and go with the window's own pages; one per open doesn't.
    leaked = (after[0] > before[0] or after[1] > before[1]
              or after[3] - before[3] >= args.times // 2)
    print("  verdict:", "LEAK: something stays behind" if leaked
          else "no dialog or handler stays behind")
    win = app.get_active_window()
    if win is not None:
        win.destroy()
    return 1 if leaked else 0


if __name__ == "__main__":
    sys.exit(main())

"""What Proccoli shows when its window can't be built: a small window that
says so, instead of a process running with nothing on screen.

``explain`` is pure (tested without a display): a settings key the
installed schema doesn't have means the two packages are from different
builds, which reinstalling both fixes; anything else points at the log.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from gi.repository import Adw, Gtk

from .. import APP_NAME, COLLECTOR, WINDOW
from .markup import plain


@dataclass(frozen=True)
class StartError:
    title: str
    body: str


def explain(exc: BaseException, log_path=None) -> StartError:
    """The error window's text for ``exc``."""
    log = f"Details are in {log_path}." if log_path else "Details are in the log."
    missing = re.search(r"unknown settings key '([^']+)'", str(exc))
    if isinstance(exc, KeyError) and missing:
        return StartError(
            f"{APP_NAME} Needs Reinstalling",
            f"The window ({WINDOW}) is newer than the installed {COLLECTOR} package: "
            f"its settings don't have “{missing.group(1)}”. Install both packages from "
            f"the same build, for example:\n\nsudo apt install --reinstall "
            f"./dist/{COLLECTOR}_*.deb ./dist/{WINDOW}_*.deb\n\n{log}")
    return StartError(f"{APP_NAME} Couldn't Start",
                      f"{type(exc).__name__}: {exc}\n\n{log}")


class StartErrorWindow(Adw.ApplicationWindow):
    def __init__(self, app, error: StartError) -> None:
        super().__init__(application=app, title=APP_NAME, default_width=520,
                         default_height=420)
        page = Adw.StatusPage(icon_name="dialog-error-symbolic", title=plain(error.title))
        body = Gtk.Label(label=error.body, wrap=True, selectable=True, justify=Gtk.Justification.CENTER)
        quit_button = Gtk.Button(label="Quit", halign=Gtk.Align.CENTER)
        quit_button.add_css_class("pill")
        quit_button.connect("clicked", lambda *_: app.quit())
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.append(body)
        box.append(quit_button)
        page.set_child(box)
        view = Adw.ToolbarView(content=page)
        view.add_top_bar(Adw.HeaderBar())
        self.set_content(view)
        self.body = body
        self.quit_button = quit_button

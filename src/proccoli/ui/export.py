"""*Export Statistics…* (main menu and Preferences → History): the user
says what to export (``ExportDialog``: this session, the last hour, day or
week, or all saved history, with an estimate of its size, and for
everything optionally the database itself), picks a folder, and the
readings are written to a new folder in it off the main loop
(``core.history_export``). Toasts on the window tell how it goes, with
*Cancel* while it runs.

Everything that touches the desktop is injected: ``ask(window,
estimate_for, callback)`` (default: ``ExportDialog``), ``choose_folder(window,
callback)`` (default: ``Gtk.FileDialog``, which goes through the desktop
portal), ``run(work, done)`` (default: a worker thread, ``done`` back on the
main loop), ``launcher(folder)`` for *Open Folder*, ``estimate`` and
``free_bytes(folder)`` (``System.free_bytes``) for the space check.

Each export also says what the machine and each device are:
``describe`` gives ``(machine, current)`` on the main loop (by default
nothing; the application passes ``export_details(ctx)``), and the
``export-hardware-addresses`` setting decides whether network cards'
addresses go in.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from gi.repository import Adw, Gio, GLib, Gtk

from ..core.history_export import (Estimate, ExportCancelled, ExportScope, estimate,
                                   export_range, scope_range)
from ..core.machine_info import machine_info
from mamadingleberry_app.core.units import format_bytes

log = logging.getLogger(__name__)


@dataclass
class ExportChoice:
    """What the user asked to export."""
    scope: ExportScope = ExportScope.SESSION
    include_database: bool = False


def estimate_text(e: Estimate) -> str:
    """"About 3.4 MB of CSV files · 1,200 rows · 2 runs"."""
    runs = "1 run" if e.sessions == 1 else f"{e.sessions:,} runs"
    return f"About {format_bytes(e.bytes)} of CSV files · {e.rows:,} rows · {runs}"


class ExportDialog(Adw.Dialog):
    """*Export Statistics*: what to export, how big it is, then *Export…*.
    ``estimate_for(scope, include_database)`` gives an ``Estimate`` (None
    when nothing is saved for it); ``chosen(ExportChoice)`` on *Export…*."""

    def __init__(self, estimate_for: Callable[[ExportScope, bool], Optional[Estimate]],
                 chosen: Callable[[ExportChoice], None]) -> None:
        super().__init__(title="Export Statistics", content_width=440)
        self.estimate_for = estimate_for
        self.chosen = chosen
        self.scopes = list(ExportScope)
        group = Adw.PreferencesGroup(
            description="Readings as CSV files, one per device, with what each "
                        "device is. Older readings are kept as minute and hour "
                        "summaries, and are exported that way.")
        self.scope_row = Adw.ComboRow(title="What to Export",
                                      model=Gtk.StringList.new([s.label for s in self.scopes]))
        self.database_row = Adw.SwitchRow(
            title="Include the History Database",
            subtitle="A copy of the database file, for your own tools")
        group.add(self.scope_row)
        group.add(self.database_row)
        self.estimate_label = Gtk.Label(xalign=0, wrap=True, margin_start=12, margin_end=12)
        for cls in ("dim-label", "caption"):
            self.estimate_label.add_css_class(cls)
        self.export_button = Gtk.Button(label="_Export…", use_underline=True,
                                        halign=Gtk.Align.END)
        self.export_button.add_css_class("suggested-action")
        self.export_button.add_css_class("pill")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=12,
                      margin_bottom=24, margin_start=24, margin_end=24)
        box.append(group)
        box.append(self.estimate_label)
        box.append(self.export_button)
        view = Adw.ToolbarView(content=box)
        view.add_top_bar(Adw.HeaderBar())
        self.set_child(view)
        self.set_default_widget(self.export_button)
        self.scope_row.connect("notify::selected", lambda *_: self._update())
        self.database_row.connect("notify::active", lambda *_: self._update())
        self.export_button.connect("clicked", lambda *_: self._export())
        self._update()

    @property
    def scope(self) -> ExportScope:
        return self.scopes[self.scope_row.get_selected()]

    @property
    def include_database(self) -> bool:
        return self.scope is ExportScope.ALL and self.database_row.get_active()

    def _update(self) -> None:
        self.database_row.set_visible(self.scope is ExportScope.ALL)
        try:
            e = self.estimate_for(self.scope, self.include_database)
        except Exception as exc:  # noqa: BLE001 - shown, not fatal
            log.warning("couldn't estimate the export: %s", exc)
            e = None
        self.estimate_label.set_label(estimate_text(e) if e is not None and e.rows
                                      else "Nothing saved for this range yet")
        self.export_button.set_sensitive(e is None or bool(e.rows))

    def _export(self) -> None:
        choice = ExportChoice(self.scope, self.include_database)
        self.close()
        self.chosen(choice)


def ask_with_dialog(window, estimate_for, callback: Callable[[Optional[ExportChoice]], None]) -> None:
    ExportDialog(estimate_for, callback).present(window)


def choose_folder_with_dialog(window, callback: Callable[[Optional[Path]], None]) -> None:
    dialog = Gtk.FileDialog(title="Export Statistics", accept_label="Export",
                            modal=True)

    def finished(d, result):
        try:
            folder = d.select_folder_finish(result)
        except GLib.Error:                  # cancelled
            callback(None)
            return
        path = folder.get_path() if folder is not None else None
        callback(Path(path) if path else None)

    dialog.select_folder(window, None, finished)


def run_in_thread(work: Callable[[], object], done: Callable[[object], None]) -> None:
    def target():
        try:
            result = work()
        except Exception as exc:  # noqa: BLE001 - reported to the user
            result = exc
        GLib.idle_add(lambda: done(result) and False)

    threading.Thread(target=target, name="proccoli-export", daemon=True).start()


def export_details(ctx) -> tuple[dict, dict]:
    """The machine, and each device's details as they are now (for
    devices the history recorded before it kept them)."""
    monitors = ctx.devices.monitors() if ctx.devices is not None else []
    current = {m.info.id: {"description": m.info.description,
                           "properties": m.described_properties()} for m in monitors}
    return machine_info(ctx.sysroot, ctx.system), current


def open_with_launcher(window, folder: Path) -> None:
    Gtk.FileLauncher.new(Gio.File.new_for_path(str(folder))).launch(window, None, None)


class StatisticsExport:
    def __init__(self, history, version: str = "", choose_folder=None, run=None,
                 launcher=None, wall_clock=None, describe=None, settings=None,
                 ask=None, estimate=estimate, free_bytes=None) -> None:
        self.history = history
        self.describe = describe or (lambda: ({}, {}))
        self.settings = settings
        self.version = version
        self.choose_folder = choose_folder or choose_folder_with_dialog
        self.ask = ask or ask_with_dialog
        self.estimate = estimate
        self.free_bytes = free_bytes
        self.choice = ExportChoice()
        self.cancel: Optional[threading.Event] = None
        self.run = run or run_in_thread
        self.launcher = launcher
        self.wall_clock = wall_clock or history.wall_clock
        self.window = None
        self.busy = False
        self.toast: Optional[Adw.Toast] = None
        self.last_folder: Optional[Path] = None

    def start(self, window) -> None:
        if self.busy:
            self._toast("An export is already running")
            return
        self.window = window
        self.history.commit()                  # what's buffered counts too
        self.ask(window, self._estimate_for, self._asked)

    def _range(self, scope: ExportScope) -> Optional[tuple[int, int]]:
        """What ``scope`` covers now (UTC ms); None when nothing is saved.
        This session is this run; with proccoli writing, the run it's
        recording."""
        db = self.history.db
        oldest = db.oldest_any() if db is not None else None
        return scope_range(scope, int(round(self.wall_clock() * 1000)),
                           self.history.session_start(), oldest)

    def _estimate_for(self, scope: ExportScope, include_database: bool) -> Optional[Estimate]:
        span = self._range(scope)
        if span is None or self.history.path is None:
            return None
        return self.estimate(self.history.path, *span, include_database=include_database)

    def _asked(self, choice: Optional[ExportChoice]) -> None:
        if choice is None:
            return
        self.choice = choice
        self.choose_folder(self.window, self._chosen)

    def _chosen(self, folder: Optional[Path]) -> None:
        if folder is None:
            return
        self.history.commit()                  # what's buffered goes too
        choice = self.choice
        span = self._range(choice.scope)
        if span is None or self.history.db is None:
            self._toast("Nothing has been recorded yet")
            return
        start, end = span
        if not self._room_for(folder, choice, span):
            return
        path, version = self.history.path, self.version
        machine, current = self.describe()
        addresses = bool(self.settings and self.settings.get("export-hardware-addresses"))
        self.busy = True
        cancel = self.cancel = threading.Event()
        toast = self._toast("Exporting statistics…", timeout=0)
        if toast is not None:
            toast.set_button_label("Cancel")
            toast.connect("button-clicked", lambda *_: cancel.set())

        def progress(done: int, total: int) -> None:
            GLib.idle_add(lambda: self._progress(done, total) and False)

        self.run(lambda: export_range(path, folder, start, end, version, scope=choice.scope,
                                      progress=progress, machine=machine, current=current,
                                      include_addresses=addresses,
                                      include_database=choice.include_database,
                                      cancel=cancel),
                 self._done)

    def _room_for(self, folder: Path, choice: ExportChoice, span) -> bool:
        """False (and says so) when the folder's disk can't hold it."""
        if self.free_bytes is None:
            return True
        free = self.free_bytes(folder)
        try:
            needed = self.estimate(self.history.path, *span,
                                   include_database=choice.include_database).bytes
        except Exception as exc:  # noqa: BLE001 - the export itself will tell
            log.warning("couldn't estimate the export: %s", exc)
            return True
        if free is None or needed <= free:
            return True
        self._toast(f"Not enough free space: the export needs about {format_bytes(needed)}, "
                    f"and {format_bytes(free)} is free")
        return False

    def _progress(self, done: int, total: int) -> None:
        if self.busy and self.toast is not None:
            self.toast.set_title(f"Exporting statistics… {done} of {total} devices")

    def _done(self, result) -> None:
        self.busy = False
        if self.toast is not None:
            self.toast.dismiss()
        if isinstance(result, ExportCancelled):
            self._toast("Export cancelled")
            return
        if isinstance(result, Exception):
            log.warning("statistics export failed: %s", result)
            self._toast(f"Couldn't export statistics: {result}")
            return
        self.last_folder = result.folder
        log.info("statistics exported to %s (%d rows)", result.folder, result.rows)
        toast = self._toast(f"Statistics exported to {result.folder.name}")
        if toast is not None:
            toast.set_button_label("Open Folder")
            toast.connect("button-clicked", lambda *_: self.open_folder(result.folder))

    def open_folder(self, folder: Path) -> None:
        if self.launcher is not None:
            self.launcher(folder)
        else:
            open_with_launcher(self.window, folder)

    def _toast(self, text: str, timeout: int = 5) -> Optional[Adw.Toast]:
        overlay = getattr(self.window, "toast_overlay", None)
        self.toast = Adw.Toast(title=text, timeout=timeout, use_markup=False)
        if overlay is not None:
            overlay.add_toast(self.toast)
        return self.toast

"""Building blocks of the Preferences pages: a page, a group, and rows for a
switch, a choice or a number, each bound to its setting (and greyed out
with a padlock while Lightweight Mode fixes it)."""

from __future__ import annotations

from gi.repository import Adw, Gtk
from ...core.profile import profile_of
from ..markup import plain


FIXED_ICON = "changes-prevent-symbolic"     # a padlock: GNOME's "locked for now"
FIXED_TIP = "Fixed while Lightweight Mode is on. Your own choice comes back when it's off."
MACHINE_TIP = ("Set for the whole machine: its recorder uses this, and an administrator "
               "changes it in /etc/proccoli/recorder.conf")


def fixed_icon(machine: bool = False) -> Gtk.Image:
    """The padlock before a setting Lightweight Mode (or, ``machine``, the
    machine recorder's settings) fixes, explaining why."""
    icon = Gtk.Image(icon_name=FIXED_ICON, tooltip_text=MACHINE_TIP if machine else FIXED_TIP)
    icon.update_property([Gtk.AccessibleProperty.LABEL],
                         ["Set for the whole machine" if machine else "Fixed by Lightweight Mode"])
    return icon


def fixed_notice(machine: bool = False) -> Adw.PreferencesGroup:
    """The top of a page with settings Lightweight Mode (or, ``machine``,
    the machine recorder) fixes, hidden until one turns up on the page."""
    group = Adw.PreferencesGroup(visible=False)
    if machine:
        row = Adw.ActionRow(title="Some settings are set for the whole machine",
                            subtitle="Proccoli shows the machine's recorder, which uses "
                                     "them; an administrator changes them in "
                                     "/etc/proccoli/recorder.conf")
    else:
        row = Adw.ActionRow(title="Some settings are fixed in Lightweight Mode",
                            subtitle="They're greyed out with a padlock, and your own choices "
                                     "come back when it's off (System → Memory Use)")
    row.add_prefix(Gtk.Image(icon_name=FIXED_ICON))
    group.add(row)
    group.row = row
    return group


class RowBuilders:
    """Pages, groups and setting-bound rows (a part of ``PreferencesDialog``)."""

    def _page(self, title: str, icon: str) -> Adw.PreferencesPage:
        page = Adw.PreferencesPage(title=title, icon_name=icon)
        self.add(page)
        profile = profile_of(self.settings)
        # First on the page; shown once a fixed setting turns up on it.
        if profile.is_lightweight:
            notice = fixed_notice()
            page.add(notice)
            self._notices[page] = notice
        if profile.machine_keys:
            notice = fixed_notice(machine=True)
            page.add(notice)
            self._machine_notices[page] = notice
        return page

    def _add(self, container, row) -> None:
        """A row into a group, or into an expander row (the column lists)."""
        if isinstance(container, Adw.ExpanderRow):
            container.add_row(row)
        else:
            container.add(row)
            self._row_counts[container] = self._row_counts.get(container, 0) + 1

    def _group(self, page, title: str, description: str = "") -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=plain(title), description=plain(description))
        page.add(group)
        return group

    def _draws(self, area, draw, *data) -> None:
        """``area.set_draw_func(draw, *data)``, remembered so ``_let_go``
        can take it back: a drawing function refers to the dialog, and
        GTK keeps it where Python's collector can't see it."""
        area.set_draw_func(draw, *data)
        self.__dict__.setdefault("_drawing_areas", []).append(area)

    def _let_go(self) -> None:
        """On ``closed``: every callback the dialog gave GTK (handlers,
        drawing functions) is taken back, so nothing keeps the closed
        dialog alive."""
        self.connections.disconnect_all()
        for area in self.__dict__.pop("_drawing_areas", []):
            area.set_draw_func(None)

    def _watch(self, key: str, callback) -> None:
        self.connections.watch(self.settings, key, callback)

    def _switch(self, group, key: str, title: str, subtitle: str = "") -> Adw.SwitchRow:
        row = Adw.SwitchRow(title=title, subtitle=subtitle, use_markup=False,
                            active=self.settings.get(key))
        self.connections.connect(row, "notify::active", lambda r, _p: self._set(key, r.get_active()))
        self._watch(key, lambda _k, v: row.get_active() != v and row.set_active(v))
        self._add(group, row)
        self.rows[key] = row
        return row

    def _combo(self, group, key: str, title: str, choices, subtitle: str = "") -> Adw.ComboRow:
        nicks = [n for n, _ in choices]
        row = Adw.ComboRow(title=title, subtitle=subtitle, use_markup=False,
                           model=Gtk.StringList.new([label for _, label in choices]))
        current = self.settings.get(key)
        row.set_selected(nicks.index(current) if current in nicks else 0)
        self.connections.connect(row, "notify::selected", lambda r, _p: self._set(key, nicks[r.get_selected()]))
        self._watch(key, lambda _k, v: v in nicks and row.get_selected() != nicks.index(v)
                    and row.set_selected(nicks.index(v)))
        self._add(group, row)
        self.rows[key] = row
        return row

    def _spin(self, group, key: str, title: str, low: int, high: int) -> Adw.SpinRow:
        row = Adw.SpinRow.new_with_range(low, high, 10)
        row.set_title(title)
        row.set_value(self.settings.get(key))
        self.connections.connect(row, "notify::value", lambda r, _p: self._set(key, int(r.get_value())))
        self._watch(key, lambda _k, v: int(row.get_value()) != v and row.set_value(v))
        self._add(group, row)
        self.rows[key] = row
        return row

    def _set(self, key: str, value) -> None:
        if self.settings.get(key) != value:
            self.settings.set(key, value)

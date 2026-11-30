"""Preferences' System rows: Lightweight Mode (and the restart it needs)
and each GPU's detailed statistics."""

from __future__ import annotations

from gi.repository import Adw, Gtk
from ...core.profile import profile_of


class SystemRows:
    """Lightweight Mode and GPU rows (a part of ``PreferencesDialog``)."""

    def _lightweight_rows(self, group) -> None:
        """The switch shows the mode Proccoli runs in now (also when it was
        started with ``--lightweight``); flipping it chooses the mode for the
        next start, which *Restart to Apply* says and offers."""
        running = profile_of(self.settings).is_lightweight
        row = Adw.SwitchRow(title="Lightweight Mode", active=running,
                            subtitle="As little memory as possible: only the Overview, Apps "
                                     "and Processes, with every device's readings on the "
                                     "Overview, and charts, icons and GPU details kept to a "
                                     "minimum")
        self.connections.connect(row, "notify::active", lambda r, _p: self._choose_lightweight(r.get_active()))
        self._add(group, row)
        self.rows["lightweight"] = row
        row = Adw.ActionRow(title="Restart to Apply",
                            subtitle="Proccoli starts again with the new mode")
        button = Gtk.Button(label="Restart Now", valign=Gtk.Align.CENTER)
        button.add_css_class("suggested-action")
        self.connections.connect(button, "clicked", lambda *_: self.restart and self.restart())
        row.add_suffix(button)
        self._add(group, row)
        self.restart_row, self.restart_button = row, button
        self._watch("lightweight", lambda *_: self._show_restart())
        self._show_restart()

    def _choose_lightweight(self, on: bool) -> None:
        """The mode for the next start (the setting)."""
        self._set("lightweight", on)
        self._show_restart()

    def _show_restart(self) -> None:
        """While the next start's mode differs from this one's."""
        running = profile_of(self.settings).is_lightweight
        pending = bool(self.settings.get("lightweight")) != running
        self.restart_row.set_visible(self.restart is not None and pending)
        if pending:
            self.restart_row.set_subtitle(
                "Lightweight Mode turns " + ("off" if running else "on") + " at the next start")

    def _gpu_rows(self, group) -> None:
        for controller in self.gpu_controllers:
            self.gpu_rows[controller.gpu.pci_slot] = self._gpu_row(group, controller)
        if not self.gpu_controllers:
            self._add(group, Adw.ActionRow(title="No GPUs Found"))

    def _gpu_row(self, group, controller) -> Adw.ActionRow:
        """A GPU's detailed-statistics switch, or a note that it has none."""
        title = controller.info.description or controller.gpu.name
        if controller.detail_class is None:
            row = Adw.ActionRow(title=title, subtitle=f"{controller.gpu.pci_slot} · "
                                "No detailed data source available", use_markup=False)
            self._add(group, row)
            return row
        name = controller.detail_class.display_name
        if controller.needs_elevation:
            name += ", needs administrator rights"
        row = Adw.SwitchRow(title=title, subtitle=f"{controller.gpu.pci_slot} · {name}",
                            active=controller.details_enabled, use_markup=False)
        self.connections.connect(row, "notify::active",
                    lambda r, _p: r.get_active() != controller.details_enabled
                    and controller.set_details_enabled(r.get_active()))
        self._add(group, row)
        return row

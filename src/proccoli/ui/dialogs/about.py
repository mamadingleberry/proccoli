"""About and Keyboard Shortcuts dialogs."""

from __future__ import annotations

from gi.repository import Adw, Gtk

from ... import APP_ID, APP_NAME, __version__
from .. import about_text

LICENSE = ("Permission to use, copy, modify, and/or distribute this software for any "
           "purpose with or without fee is hereby granted. (Zero-Clause BSD)")

from ..shortcuts import SHORTCUTS  # noqa: F401  (the dialog's list; tests read it here too)


def about_dialog(debug_info: str = "",
                 release_notes: about_text.ReleaseNotes = about_text.NO_NOTES
                 ) -> Adw.AboutDialog:
    """*About Proccoli*: what it does, its links, who makes it and what it
    builds on (``ui/about_text.py``), this release's notes, and
    ``debug_info`` under *Troubleshooting*."""
    dialog = Adw.AboutDialog(
        application_name=APP_NAME, application_icon=APP_ID, version=__version__,
        developer_name=about_text.DEVELOPER, comments=about_text.COMMENTS,
        website=about_text.HOMEPAGE, issue_url=about_text.ISSUES,
        developers=[f"{about_text.DEVELOPER} {about_text.DEVELOPER_URL}"],
        license_type=Gtk.License.CUSTOM, license=LICENSE)
    for title, url in about_text.LINKS:
        dialog.add_link(title, url)
    for title, names in about_text.CREDITS:
        dialog.add_credit_section(title, list(names))
    for title, names in about_text.ACKNOWLEDGEMENTS:
        dialog.add_acknowledgement_section(title, list(names))
    if release_notes:
        dialog.set_release_notes_version(release_notes.version)
        dialog.set_release_notes(release_notes.markup)
    if debug_info:
        dialog.set_debug_info(debug_info)
        dialog.set_debug_info_filename(f"{APP_NAME.lower()}-{__version__}-details.txt")
    return dialog


def about_facts(profile_name: str = "", recorder: str = "", sysroot=None,
                env=None) -> dict:
    """What the *Troubleshooting* page lists: versions, the system, the
    session, the running profile and which recorder the window follows."""
    import os
    import platform
    import gi
    from gi.repository import GLib
    from mamadingleberry_app.core.sysroot import SysRoot
    root = sysroot or SysRoot("/")
    facts = {
        "Version": __version__,
        "Operating system": about_text.os_name(root.read_text("/etc/os-release")),
        "Kernel": root.read_line("/proc/sys/kernel/osrelease") or "",
        "Python": platform.python_version(),
        "PyGObject": gi.__version__,
        "GTK": f"{Gtk.get_major_version()}.{Gtk.get_minor_version()}.{Gtk.get_micro_version()}",
        "libadwaita": f"{Adw.get_major_version()}.{Adw.get_minor_version()}."
                      f"{Adw.get_micro_version()}",
        "GLib": f"{GLib.MAJOR_VERSION}.{GLib.MINOR_VERSION}.{GLib.MICRO_VERSION}",
    }
    facts.update(about_text.session_facts(os.environ if env is None else env))
    facts["Mode"] = profile_name
    facts["Recorder"] = recorder
    return facts


def shortcuts_dialog():
    """Adw.ShortcutsDialog (libadwaita >= 1.8), else a GtkShortcutsWindow."""
    if hasattr(Adw, "ShortcutsDialog"):
        dialog = Adw.ShortcutsDialog()
        for title, items in SHORTCUTS:
            section = Adw.ShortcutsSection(title=title)
            for name, accel in items:
                section.add(Adw.ShortcutsItem(title=name, accelerator=accel))
            dialog.add(section)
        return dialog
    groups = "".join(
        f'<child><object class="GtkShortcutsGroup"><property name="title">{title}</property>'
        + "".join(f'<child><object class="GtkShortcutsShortcut">'
                  f'<property name="title">{name}</property>'
                  f'<property name="accelerator">{accel.replace("<", "&lt;").replace(">", "&gt;")}'
                  f'</property></object></child>' for name, accel in items)
        + "</object></child>" for title, items in SHORTCUTS)
    xml = ('<interface><object class="GtkShortcutsWindow" id="w"><property name="modal">1'
           '</property><child><object class="GtkShortcutsSection">'
           f"{groups}</object></child></object></interface>")
    return Gtk.Builder.new_from_string(xml, -1).get_object("w")

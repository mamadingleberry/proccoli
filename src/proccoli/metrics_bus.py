"""Where the recorder's D-Bus service lives: its bus name, object path
and interface. Kept apart from ``metrics_service`` so a client (the
window, ``proccoli --watch``) can find the recorder without loading the
service or every device module."""

from . import APP_ID

BUS_NAME = f"{APP_ID}.Metrics"
OBJECT_PATH = "/" + BUS_NAME.replace(".", "/")
INTERFACE = BUS_NAME


def recorder_connection():
    """The bus a reader finds the recorder on: the session bus, unless
    only the machine recorder (on the system bus) serves the readings."""
    from gi.repository import Gio, GLib
    session = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    if _has_owner(session):
        return session
    try:
        system = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    except GLib.Error:
        return session
    return system if _has_owner(system) else session


def _has_owner(connection) -> bool:
    from gi.repository import GLib
    try:
        reply = connection.call_sync(
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
            "NameHasOwner", GLib.Variant("(s)", (BUS_NAME,)), GLib.VariantType("(b)"),
            0, 1000, None)
    except GLib.Error:
        return False
    return bool(reply.unpack()[0])

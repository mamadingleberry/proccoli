"""Where the recorder's D-Bus service lives: its bus name, object path
and interface. Kept apart from ``metrics_service`` so a client (the
window, ``proccoli --watch``) can find the recorder without loading the
service or every device module."""

from . import APP_ID

BUS_NAME = f"{APP_ID}.Metrics"
OBJECT_PATH = "/" + BUS_NAME.replace(".", "/")
INTERFACE = BUS_NAME

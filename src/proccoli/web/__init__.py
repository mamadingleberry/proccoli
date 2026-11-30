"""``proccoli --web``: this computer's readings in a browser, served on
``127.0.0.1`` only, without Gtk.

- ``access``: who may ask what: the token, its cookie, and the ``Host``,
  ``Origin`` and method checks (display-free, no server);
- ``api``: the answers, as JSON and Server-Sent Events (display-free);
- ``server``: the libsoup server on the GLib main loop that ties them to
  the recorder's readings, the history and the process table;
- ``run``: the program: socket activation, the token, leaving when idle;
- ``static/``: the page itself (HTML, CSS and plain JavaScript modules,
  nothing from another site).
"""

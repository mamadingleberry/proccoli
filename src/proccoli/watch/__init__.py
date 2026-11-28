"""``proccoli --watch``: the recorder's readings, the processes and the
logs in the terminal, without Gtk, so it works over SSH and on a machine
without a screen.

- ``client``: the D-Bus client of the running recorder, and the
  line-per-update output for pipes and ``--plain``;
- ``state``: what the view shows (display-free; keys become calls on it);
- ``logs``: follows Proccoli's log files from the moment it starts;
- ``render``: pure arithmetic from the state and a size to screen lines;
- ``terminal``: the curses shell and the main loop that ties them up.
"""

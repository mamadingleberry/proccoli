# Bug 45: proccoli --url prints an address that doesn't open

Plan: [plan/bugs/bug-45-proccoli-url-prints-an-address-that-doesnt-open.md](../../plan/bugs/bug-45-proccoli-url-prints-an-address-that-doesnt-open.md)

*Fixed (2026-11-30); ships in the next release.*

### Cause

The browser view is served by `proccoli-web.service`, which systemd
starts from `proccoli-web.socket` on the first request. The socket is
off until something starts it: the window's *Open in Browser*
(`web/opener.py`) runs `systemctl --user start proccoli-web.socket`
first. `proccoli --url` (`web/run.py`'s `show_url`) only prints the
address, so on a computer where *Open in Browser* hasn't run since
login, the address it prints doesn't load. The user guide says to open
that address, with nothing about starting it.

### Options

| Option | How | For | Against |
|---|---|---|---|
| *1 (recommended)* | `--url` starts the socket as *Open in Browser* does, then prints the address; when it can't (no `systemctl`, it fails, or another `--port`, which the socket doesn't listen on), it still prints the address, says on stderr why it won't open and to run `proccoli --web`, and exits 1 | The address it prints works, from a terminal or a script; one way to start the view for both front ends | `--url` now changes something (starts a socket that stops by itself when idle) |
| 2 | Only the guide and `--help` say to run `systemctl --user start proccoli-web.socket` first | No code change | Two commands for one task; systemd's names in the user guide |
| 3 | The install turns the socket on at login | Always there | A listening port for every user, used or not: the design keeps it off until asked |

### Decision

Option 1, taken provisionally (2026-11-30) after the user asked to fix
it ("Log and fix the --url bug"); confirmed with *What next?*.
`web/opener.py` gains `start_socket(system)`, the synchronous start both
`--url` and tests use; *Open in Browser* keeps its asynchronous start,
since it runs in the window.

# In a browser

[User guide](../USER-GUIDE.md) › In a browser

## Opening it

Proccoli can also show your computer in a web browser on the same
computer: a page you can keep in a browser tab, on a second monitor for
example. It reads from the recorder, like the window, so it shows the
same readings and history.

- **From the window:** the main menu (the Proccoli logo) → *Open in
  Browser*. Proccoli starts the browser view and opens it in your
  default browser.
- **From a terminal:** `proccoli --url` starts the browser view and
  prints the page's address; open it in any browser on this computer.
  If it can't start the view, it still prints the address and says why;
  `proccoli --web` then serves it instead. `proccoli --web` runs the browser
  view in the terminal instead, until Ctrl+C, and prints the address too.

The address carries a sign-in code after its `#`, so only you can open
the page. Each code works once: the page takes it out of the address
bar as it signs in, so a bookmark or an address from your history won't
sign you in again. For another page, choose *Open in Browser* again or
run `proccoli --url` for a new address. A page stays signed in for up to
12 hours, or until the browser view stops; then it says *Locked* and
how to get a new address, as it does when opened without the code.

The browser view starts on the first visit and stops by itself about 5
minutes after the last page is closed, so it uses nothing while nobody
looks.

The browser view also shows this user guide, at
`http://127.0.0.1:8737/guide/`: the window's *Help* (F1) opens it there.
The guide needs no sign-in code; it shows nothing about your computer.
It works without a network, the README included; only links to the
project's website, such as the security policy, go online.

## What it shows

<img src="../screenshots/browser-dashboard-light.png" alt="Proccoli in a browser: a tile per device, the usage chart over the last hour and the busiest processes">

- **A tile per device:** its name in bold, its usage as a big number,
  and a detail line under it (the speed, how much memory is used, the
  read and write speeds). Each tile's colored top edge matches its line
  in the chart.
- **Usage:** a chart of every device's usage over the last *5 Minutes*,
  *1 Hour*, *24 Hours* or *7 Days*, from the history, kept up to date
  live. Gaps are times nothing was recorded.
- **Busiest Processes:** the ten processes using the most processor,
  with their user, processor, memory and graphics use, updated every
  2 seconds. Hover over a row to see its process ID.

The page follows your system's light or dark style, and its colors are
told apart with color blindness.

## What it doesn't do

- **Only this computer:** the browser view answers only on this
  computer's own address (`127.0.0.1`, port 8737), never on the network;
  phones and other computers can't open it.
- **Only reading:** you can't end a process or change a setting from
  the browser. Use the window for that.
- **Nothing from the internet:** the page loads nothing from any other
  site, and works without an internet connection.

## When the page can't show readings

- **"Proccoli's recorder isn't running":** the tiles and chart need the
  recorder. It starts with your session; to start it now, run
  `systemctl --user start proccoli`.
- **"Proccoli couldn't start the browser view":** *Open in Browser*
  needs systemd; without it, run `proccoli --web` in a terminal and open
  the address it prints.
- **"The web view needs libsoup 3":** install it with
  `sudo apt install gir1.2-soup-3.0` (GNOME desktops already have it).
- **Port 8737 is taken:** `proccoli --web --port N` uses another port
  between 1024 and 65535 (and `proccoli --url --port N` prints its
  address, which opens while that `proccoli --web` runs).

More in [Troubleshooting](troubleshooting.md).

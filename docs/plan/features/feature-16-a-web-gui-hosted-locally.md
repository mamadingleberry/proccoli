# Feature 16: A Web GUI, hosted locally (brainstorm)

Design note: [design/features/feature-16-a-web-gui-hosted-locally.md](../../design/features/feature-16-a-web-gui-hosted-locally.md)

**Goal:** see Proccoli in a browser: the Overview, each device's charts
and the history, served by the machine itself, without GTK. Useful on a
machine without a desktop (with `proccoli-metrics` from Feature 15), from a
phone on the couch, or in a second monitor's browser tab.

*✅ Built (2026-11-30); ships in the next release.*

**Status: a brainstorm, refined in three rounds (2026-11-28), then
settled with the user's answers below.** The proposal below is ready to turn into steps once the
user answers the questions at the end. The first draft is kept at the
bottom.

## Refinement rounds

### Round 1: start from what exists now

The first draft predates the recorder. Since then, `proccoli` (the
recorder) runs as a systemd user service and already serves every
reading as JSON over D-Bus (`Devices()`, the `Readings` signal), and
`proccoli --watch` (Feature 40) is a third client of it: it reads that
JSON without loading a device class, and the processes from `/proc`
only while they're shown. A web view is the same thing with a browser
at the end instead of a terminal.

- **Changed: its own process, not inside the recorder.** `proccoli
  --web`, a fourth client of the recorder, like `--watch`. A web bug
  can't stop recording, and the recorder stays as small as it is. The
  first draft leaned the other way because then the recorder was the
  only thing with live readings; now every client has them over D-Bus.
- **Changed: history from the database read-only,** as the window
  does (`HistoryStore` read-only), not from the recorder.
- **Kept:** read-only, localhost, plain JavaScript and `<canvas>`, no
  CDN, no build step.

### Round 2: cost and safety, measured

- **The server: libsoup 3, not `http.server`.** Measured here:
  Python with Gio is 19.4 MB, plus libsoup's server is 21.4 MB, plus
  `http.server` on its thread is 27.1 MB. libsoup runs on the GLib main
  loop that the D-Bus client already uses (no threads, no hand-off
  between them), and does TLS and WebSockets if they're needed later.
  It's a system package (`gir1.2-soup-3.0`) that every GNOME desktop
  already has, since GNOME Shell depends on it; a headless machine adds
  it. Gio's own `SocketService` would need a hand-written HTTP parser,
  which is the wrong place to save 2 MB.
- **Nothing runs until it's used: systemd socket activation.** A
  `proccoli-web.socket` user unit listens on `127.0.0.1`; the first
  request starts `proccoli --web`, which exits after a few minutes with
  no page open. An idle machine pays nothing, which is what *Memory and
  CPU* asks ("do no work nobody sees"). Without systemd, `proccoli
  --web` runs in the foreground until Ctrl+C.
- **The token, done so it doesn't leak:** a random per-user token in
  `$XDG_STATE_HOME/proccoli/web-token` (`0600`). `proccoli --web --url`
  prints `http://127.0.0.1:PORT/#token`; the page reads it from the
  `#fragment` (which browsers never send to servers or in `Referer`),
  trades it once for an `HttpOnly`, `SameSite=Strict` cookie, then
  wipes the fragment from the address bar. Every request also checks
  the `Host` header (against DNS rebinding) and refuses any `Origin`
  but its own; only `GET`, no CORS.
- **Live readings: Server-Sent Events,** one stream per page, fed
  straight from the D-Bus `Readings` signal: the recorder's JSON is
  passed on as it is, so the server never parses a snapshot. The
  browser reconnects by itself.
- **Processes on localhost: shown.** The first draft hid process names
  by default, but on localhost with a token only the same user can see
  them, and the window shows them anyway. The network (Feature 17) is
  where they're hidden by default.

### Round 3: the smallest useful first slice

Cut to what's worth having on day one, in the order it's built:

1. `proccoli --web` serves one page: the **Overview** as cards with
   each device's name, reading and a thin live bar (what `--watch`'s
   Overview shows), fed by SSE. No charts yet.
2. **Charts:** each card gets its chart of the chosen time range, from
   the history (`/api/history`), then extended live. One small canvas
   module draws the same look as the window (filled area, axes, the
   "not running" shading).
3. **Socket activation and the token** (`--url`, the cookie).
4. **The window's *Open in Browser*** (the main menu), which opens
   `--url`'s address.
5. **Later:** device pages with every chart and property, the busiest
   processes, a Prometheus `/metrics` endpoint (plain text, a few
   lines; only if wanted, question 4).

**The proposal, after three rounds:**

The diagram is in the [design note](../../design/features/feature-16-a-web-gui-hosted-locally.md).

**Steps** (all done 2026-11-30; the page's files are in
`src/proccoli/web/static/` rather than `data/web/`, so the package's
split ships them with the code):

| Step | Create / change | Test |
|---|---|---|
| F16.1 | `web/server.py`: libsoup server on `127.0.0.1`, `/` and static files from `data/web/`, `Host` and `Origin` checks, only `GET` | A request with a wrong `Host` or `Origin`, or a `POST`, is refused; a free port is picked |
| F16.2 | `/api/devices`, `/api/live` (SSE straight from the recorder's `Readings`, through `watch/client.py`'s `WatchClient`) | A private bus with a recorder: a reading arrives as an SSE event |
| F16.3 | `data/web/`: `index.html`, `overview.js`, no framework: a dashboard in the manner of a home-server admin page (answer 2): a row of summary tiles (each a big number with its label: processor, memory, each GPU, network down and up), then a large chart of the chosen range, then the busiest processes | A smoke test fetches the page and its modules; a static check that no URL leaves the machine |
| F16.4 | `/api/history` from `HistoryStore` read-only; `chart.js` on `<canvas>` | Buckets match the window's for the same range |
| F16.5 | The token: `web-token` (`0600`), `--url`, fragment-to-cookie exchange | Without the cookie: 401; the token never appears in a server log |
| F16.6 | `proccoli-web.socket` and `.service` user units; exit after idle; *Open in Browser* | The unit files pass `systemd-analyze verify`; idle exit with an injected clock |

**Open questions for the user** (fewer than the first draft's; rounds
1–3 settled the rest as proposals):
1. Who is it for first: you in a browser on the same machine, or a
   phone or tablet on the home network? The second needs Feature 17's
   network listening, TLS included, before it's useful.
2. Should it look like the window (the same cards, colors and charts),
   or be a simpler dashboard like `--watch`'s Overview?
3. Read-only for good? (Ending a process from a browser needs the root
   helper and a password prompt a web page can't show safely.)
4. Is a Prometheus `/metrics` endpoint wanted, for Grafana and the like?

**Cost (refinement rounds, 16 and 17 together):** 2.7 min; 11 model calls; 14,578 output tokens, 21,594 new input tokens, 2,287,044 cached input tokens re-read; ~$0.92 at API prices.

**Built (2026-11-30):** found while checking it against a real
recorder and fixed with a test each: the chart's canvas grew without end
(its height followed the drawing buffer the chart sizes from it), and
seven devices repeated a color (the palette now has seven). Left as they
are: three drives all named "NVMe Drive" on their tiles (the recorder's
names), and a network tile shows "–" as its big value (no usage percent).

**Pictures (2026-11-30):** the guide's *In a browser* page shows the
browser view (`tests/ui/browser_shot.py`: the real server, made-up
readings, headless Firefox). The window's pictures weren't refreshed:
shot on Ubuntu 26.04 (libadwaita 1.9) they all change style, and most
users run 24.04, so the user chose to retake them on the 24.04 machine
before the next release (*Preferences › System* still shows the old
*Lightweight Mode* subtitle until then).

**Settled with the user (2026-11-28):**
1. *Who first?* "a": you, in a browser on this machine. So
   `127.0.0.1` only; a phone comes with Feature 17.
2. *Look?* "mirror something like pihole": its own simpler dashboard,
   not the window's cards. A row of summary tiles with big numbers, a
   large chart under them, then the busiest processes, the way a
   home-server admin page reads at a glance. The layout is the model; no
   other product's name, logo or colors.
3. *Read-only for good?* "only local for now": read-only and on this
   machine only, for now; actions and other devices can be asked for
   later.
4. *A `/metrics` endpoint?* Not answered, so not in this feature.

## The first draft (kept for history)

**Status (then): a brainstorm, not a design yet.** The choices below need the
user's answers before steps can be written.

**What already makes it possible:**
- **The data is already separate from the window:** the history
  database (v0.3.0, with device details since v0.5.0) and, with Feature 13, a
  display-free process that keeps it current. A web server inside
  `proccoli-metrics` can read the same `Monitor`s and the same database.
- **The rules for charts are display-free:** time ranges and points
  (`ticker.history_plan`), units and formatting (`core/units.py`),
  palettes (`core/palette.py`), axes ticks (`ui/axes.py` is pure). A web
  page can be sent ready-to-draw series, so the browser only draws.

**Where it runs (options):**

| | Inside `proccoli-metrics` | Its own process, `proccoli-web` |
|---|---|---|
| Live readings | the collector's own, no second reader | reads the database (10 s behind) or asks the collector |
| Install | one service | one more unit, its own package (Feature 15) |
| Failure | a web bug can stop recording | isolated |

*Leaning:* inside `proccoli-metrics`, off by default, behind a setting;
split later if it grows.

**How it's served, with only system packages** (no pip, no build step,
the project's rule):
- **Server:** Python's `http.server` on its own thread, or
  `Gio.SocketService` on the main loop (already a dependency, no
  threads). JSON for data; **Server-Sent Events** for live readings
  (one-way, plain HTTP, reconnects by itself, no WebSocket library).
- **Page:** static HTML, CSS and plain JavaScript modules shipped with
  Proccoli, no framework and no bundler. Charts drawn on `<canvas>` with
  the same look (fill, axes, the "not running" dither of v0.4.0) from a
  small hand-written drawing module, or SVG. No CDN: everything is
  served locally, so it works offline and leaks nothing.
- **API sketch:** `GET /api/devices` (with details, v0.5.0),
  `GET /api/history?device=…&range=1-hour` (points ready to draw, from
  `HistoryDb.buckets`), `GET /api/live` (SSE: every reading),
  `GET /api/processes?top=10` (optional, see privacy).

**Security, which decides most of the design:**
- **Listens on `127.0.0.1` only by default:** a browser on the same
  machine, nothing else. Listening on the network is Feature 17's question.
- **Even on localhost, other users and web pages can reach a local
  port:** so a random per-user token in the URL or a cookie (printed by
  `proccoli-metrics --web-url`, opened by the GUI's *Open in Browser*),
  `Host` header checks against DNS rebinding, no CORS, and only `GET`.
- **Read-only:** no ending processes or changing priorities from the
  web, ever, at least to start: those need the root helper and a
  password prompt the browser can't show safely.
- **Process names and command lines are personal:** off by default in
  the web view, a setting to turn on.

**What it could show, in order of cost:**
1. The Overview: a card per device with its current reading and a chart
   of the chosen range (from the history, then live).
2. A device page: its charts and its properties.
3. The busiest apps and processes (if allowed).
4. GPU Details tabs (the detail readings are already in the history as
   `detail/<key>` columns).

**Leaning, as a first slice:** inside `proccoli-metrics`, localhost only
with a token, read-only, the Overview and device pages from the history
plus SSE live readings, plain JS and canvas. Everything else waits.

**Open questions for the user:**
1. Who is it for first: you on the same machine, a phone or tablet on
   the home network (that's Feature 17's security questions), or a
   headless server?
2. Should it look like the GTK app (same cards and colors), or be its
   own simpler dashboard?
3. Read-only forever, or eventually actions (end a process) behind
   extra confirmation?
4. Is a Prometheus-style `/metrics` endpoint wanted too, so existing
   tools (Grafana and the like) can read Proccoli? It's cheap to add next
   to the JSON API.

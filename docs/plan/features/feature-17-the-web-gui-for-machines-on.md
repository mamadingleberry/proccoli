# Feature 17: The Web GUI for machines on the local network (brainstorm)

Design note: [design/features/feature-17-the-web-gui-for-machines-on.md](../../design/features/feature-17-the-web-gui-for-machines-on.md)

**Goal:** one Web GUI (Feature 16) showing several machines at home or in a
small office, each running `proccoli-metrics`: a list of machines, each
with its Overview, and charts that compare them.

*Open; settled with the user (2026-11-28), ready to build after
Feature 16.*

**Status: a brainstorm, refined in three rounds (2026-11-28), then
settled with the user's answers below.** The proposal below replaces the first draft's network
service, pairing and certificates with SSH, for the reasons in round 1.
The first draft is kept at the bottom.

## Refinement rounds

### Round 1: SSH instead of a new network service

The first draft had every machine listen on the network, then add
pairing codes, pinned self-signed certificates, tokens and interface
rules to make that safe: most of the work, and most of the risk. But
the machines in question run Linux, the user already reaches them over
SSH (they asked for `--watch` to work over it), and SSH already does
authentication (keys), encryption, host checking (`known_hosts`) and
crossing routers.

- **Changed: the hub reads each machine over SSH.** It runs `ssh -o
  BatchMode=yes HOST proccoli --watch --json` through `System`'s stream
  reader. That's a new `--json` output for `--watch`: the recorder's
  `Devices()`, then each `Readings` payload as it comes, a line each.
  It's the plain line output of Feature 40 with JSON instead of text.
  The remote machine opens **no port** and runs nothing new until the
  hub looks at it; the stream stops when the hub stops looking.
- **History:** `ssh HOST proccoli --history --json --range 1-day`
  (one-shot buckets from that machine's own database). Each machine
  keeps its own history, as the first draft's *pull first* proposed.
- **Dropped:** pairing codes, pinned certificates, the network setting
  on every machine, the "never on a public network" rule. None are
  needed when nothing listens.

### Round 2: what SSH costs, and the gaps it leaves

- **Keys must work without a prompt** (`BatchMode=yes`): a machine
  that asks for a password shows as "can't connect: set up an SSH key"
  with the command (`ssh-copy-id HOST`), rather than hanging.
- **Tighter, optional:** in the remote's `authorized_keys`, a key
  limited to `command="proccoli --watch --json"` can read and do
  nothing else. The user guide would show how; Proccoli doesn't edit
  anyone's keys.
- **Cost:** on the hub, an `ssh` client per machine shown (a few MB
  each). On each machine, one `proccoli --watch --json` while it's
  shown: smaller than `--watch`'s 28 MB, since there's no curses and no
  process table. One connection per machine (`ControlMaster`) carries
  both the stream and the history calls.
- **Offline and back:** the stream ending means offline; the hub tries
  again with a growing wait (5 s up to a minute).
- **Clocks:** the stream's first line carries the remote's clock; more
  than a few seconds off from the hub's and the machine's card says so
  (times are UTC epoch milliseconds everywhere, so a clock in sync
  lines up).
- **Finding machines:** the hosts in `~/.ssh/config` are offered as a
  list to pick from; typing a host covers the rest. mDNS (Avahi, on the
  system bus here) is left for later: with nothing listening, there's
  nothing to announce, and the SSH config already names your machines.
- **The gap: a phone on the couch.** A phone's browser can't use SSH.
  Showing the hub to other devices means Feature 16's server listening
  on the home network, with TLS and a token: the first draft's
  questions, but for one machine (the hub) instead of every machine.
  That's kept as a later, separate step, and question 3 below.

### Round 3: the smallest useful path

1. **`proccoli --watch --json`** (and `--history --json`): useful on
   its own (scripts, `jq`), and the only thing a remote machine needs.
2. **A remote source in the hub:** `RemoteMachine(host)` keeps the
   `ssh` stream, reconnects, and turns each line into the same readings
   the local `WatchClient` gives, so pages don't care where they come
   from.
3. **The hub page** (Feature 16's `proccoli --web`): a card row per
   machine (name, status, each device's bar), machines picked from the
   SSH config or typed. They're kept in a small file
   (`$XDG_CONFIG_HOME/proccoli/machines`), not in GSettings: it's a
   list a person may edit.
4. **Comparison charts:** one chart, one line per machine, for one
   kind of device (all processors, the last day). It's one history call
   per machine, on the same time grid.
5. **Later, if wanted:** the hub reachable from a phone on the home
   network (TLS, token), and the GTK window showing another machine's
   devices through the same `RemoteMachine` (its `RemoteDeviceManager`
   already takes readings from outside).

**Draft steps** (once the questions are answered):

| Step | Create / change | Test |
|---|---|---|
| F17.1 | `proccoli --watch --json`: devices, then each reading, one JSON object a line, with the clock on the first | A private bus with a recorder: lines parse; the first has `time` and `devices` |
| F17.2 | `proccoli --history --json --device ID --range R`: buckets from the database, read-only | Buckets match the window's for a test database |
| F17.3 | `watch/remote.py`: `RemoteMachine(host, system)` over `System.stream_reader()`, read through `RecorderClient` with a `JsonLines` transport (`client/transports.py`; moved here from Feature 44 on 2026-12-04): `ssh -o BatchMode=yes`, `ControlMaster`; offline, reconnect with backoff, clock check | `FakeStreamReader` feeds lines; an exit shows offline and schedules a retry (injected clock); a password prompt shows the key hint |
| F17.4 | The machines file, with hosts offered from `~/.ssh/config` | Parsing `Host` lines (wildcards skipped) |
| F17.5 | The hub page in Feature 16's `data/web/`: a row per machine | A smoke test with two fake machines, one offline |
| F17.6 | Comparison charts | Two machines' buckets on one grid |
| F17.7 | The hub on the home network (answer 3): `proccoli --web --network` listens on the interfaces you pick, never on one NetworkManager calls public; TLS with a self-signed certificate made on first run (its fingerprint shown in the window and in `--url`, to check once in the phone's browser), the token as on localhost | A request from another address without the token: 401; plain HTTP refused; a public-zone interface isn't listened on |
| F17.8 | Process names from every machine (answer 4), in each machine's busiest processes | The hub page lists a remote machine's processes |

**Open questions for the user:**
1. Are all the machines ones you already reach with `ssh` and a key?
   (If some aren't, a listening service comes back into the picture
   for them.)
2. Which comes first: the hub as a web page (needs Feature 16), or your
   GTK window showing other machines (step 5's second half), with no
   browser involved?
3. Do you want to see the hub from a phone or another computer on the
   home network? If yes, that's the TLS-and-token step, for the hub
   alone.
4. Process names from other machines: shown, hidden, or a setting?
   (Over SSH it's your own account on each machine either way.)

**Cost (refinement rounds, 16 and 17 together):** 2.7 min; 11 model calls; 14,578 output tokens, 21,594 new input tokens, 2,287,044 cached input tokens re-read; ~$0.92 at API prices.

**Settled with the user (2026-11-28):**
1. *SSH keys?* "ssh keys": every machine is reached with `ssh` and a
   key, so the hub reads them over SSH (`BatchMode=yes`); nothing listens
   on the remote machines.
2. *Which first?* "the hub as a web page": Feature 16's page, built
   first, gets the machines (the window showing other machines waits).
3. *From a phone or another computer?* "yes": the hub alone listens on
   the home network, with TLS and the token (F17.7). Feature 16 stays
   local until then.
4. *Process names from other machines?* "shown" (F17.8).

## The first draft (kept for history)

**Is it possible? Yes.** It's what tools like Netdata, Glances (server
mode) and Cockpit with PCP do. The parts are well known; the work is in
choosing a small, safe subset. This section is where to begin.

**The pieces, each with the simplest option first:**

1. **Each machine exposes its data.** Feature 16's API, listening on the
   network instead of localhost (a setting, off by default). Nothing new
   beyond that switch, which is exactly why the security below matters.
2. **Finding machines.** *DNS-SD over mDNS* (what printers and Chromecasts
   use): each collector announces `_proccoli._tcp` through Avahi, which
   Ubuntu and Debian desktops already run, over D-Bus with Gio (no new
   dependency). The hub lists what it hears. Fallback: type a host name
   or address.
3. **Trust (pairing).** The first time, the hub shows the machine's name
   and a short code; the machine shows the same code (in its GUI, or
   `proccoli-metrics --pair`); the user confirms both, like Bluetooth.
   They exchange a long random token, and the hub remembers the
   machine's TLS certificate fingerprint (self-signed, pinned, no
   certificate authority needed). After that the hub sends the token on
   every request and refuses a different certificate.
4. **Encryption.** HTTPS with that pinned self-signed certificate,
   through Python's `ssl` (standard library, no new package).
5. **Getting the data to the hub (two models):**

| | The hub pulls (asks each machine) | Machines push to the hub |
|---|---|---|
| Live view | SSE from each machine, straight to the browser or via the hub | each machine sends readings as they're taken |
| History | asked when shown, from each machine's own database | the hub keeps a copy of everyone's history |
| A machine off | shown as offline; its history comes back with it | the hub has the history up to when it went off |
| Storage | nothing new | the hub's database grows per machine |
| Firewall | the hub must reach each machine | each machine must reach the hub |

   *Leaning:* **pull first**. Each machine keeps its own history (it
   already does), the hub stores only the paired machines and their
   tokens, and nothing is copied. Push (a hub that remembers machines
   that are now off) can come later.
6. **Comparing machines:** the API's time-aligned buckets
   (`HistoryDb.buckets`) already put every device on the same grid, so
   "processor use on all machines, last day" is one request per machine,
   drawn on one chart. Clocks: times are UTC epoch milliseconds
   everywhere, so machines line up as long as they keep time (NTP);
   the hub shows a warning when a machine's clock is off by more than a
   few seconds.

**Risks and limits:**
- **Exposure:** a network-facing service shows hardware details and
  usage patterns (when someone's at the computer). Off by default,
  paired-only, read-only, process names off, and the README says plainly
  what's shared.
- **Guest and public networks:** listening only on interfaces the user
  picks, and never on a network NetworkManager marks as public.
- **mDNS doesn't cross routers or VLANs:** typed addresses cover those.
- **Scale:** a home or small office (2–20 machines) is the target, not
  a fleet; larger setups are what Prometheus and Grafana are for (Feature
  16's question 4).

**Where to begin (a path in small, useful steps):**
1. Feature 13 (the collector) and Feature 16's first slice (localhost web
   view): everything else builds on them.
2. A read-only API on the network with a token typed by hand (no
   discovery, no pairing UI): proves the model between two of your own
   machines.
3. The hub page: a list of typed addresses, each machine's Overview
   cards, offline shown as such.
4. TLS with pinned certificates, and pairing with codes, replacing the
   hand-typed token.
5. mDNS discovery.
6. Comparison charts across machines.
7. Maybe later: push, so the hub remembers machines that are off.

**Open questions for the user:**
1. Which machines do you have in mind (all Linux? servers, laptops that
   come and go?), and roughly how many?
2. Should the hub be any machine's Web GUI (every install can be a hub),
   or one chosen machine?
3. Pull (each machine keeps its own history; an off machine shows
   nothing new) or push (the hub keeps everyone's history) as the first
   model?
4. Is showing process names across the network ever wanted, or should
   remote views be devices only?

# Feature 73: Datadog-like monitoring in the Web GUI

Plan: [plan/features/feature-73-datadog-like-monitoring-in-the-web-gui.md](../../plan/features/feature-73-datadog-like-monitoring-in-the-web-gui.md)

*Needs your input: a larger design discussion before any steps.*

### Context

Proccoli's recorder (`proccoli`) keeps every reading in the SQLite
history and serves live readings over D-Bus. The Web GUI planned in
[Feature 16](feature-16-a-web-gui-hosted-locally.md) shows the Overview,
each device's charts and the history in a browser, and
[Feature 17](feature-17-the-web-gui-for-machines-on.md) extends it to
several machines on the local network. Both mirror what the window
already shows.

The user wants the Web GUI to go further, towards some of what Datadog
does. That is a much larger design: it touches the history's schema and
retention, the recorder's work (alert rules run where the readings are),
the Web GUI's shape, and possibly who Proccoli is for (`AUDIENCE.md`
names server administrators and fleets as *not* the audience).

### Candidate parts (to choose from in the discussion)

| Part | What it would be in Proccoli | Touches |
|---|---|---|
| Dashboards | Pages you build from chart, number and table widgets, saved and shared between machines | Web GUI, a dashboard store |
| Metrics explorer | Any reading from the history, filtered, grouped and compared over any range | the history's query layer |
| Monitors and alerts | Rules on readings (thresholds, sustained change, *no data*), checked by the recorder, notifying on the desktop, by email or a webhook | recorder, settings, notifications |
| Events timeline | Apps starting and ending, devices added and removed, the recorder stopping, updates and reboots, marked on every chart | recorder, history schema |
| Logs beside metrics | The system journal next to the charts for the same minutes | recorder or Web GUI, privacy |
| Machine map | Every machine as a tile, colored by a reading (with Feature 17) | Feature 17 |
| Process history | Each app's processor and memory over time, not only now | history size and schema |
| Tags | Labels on machines and devices to filter and group by | history schema, settings |
| Notebooks | Notes with live charts, for looking into what happened | Web GUI |

### Questions for the user

1. **Which parts,** and which first?
2. **One machine or several:** is this mainly for one computer, or does
   it build on Feature 17's network of machines (and so on a central
   history)?
3. **The audience:** does this stay a desktop app for people at home and
   small offices, or widen towards administrators of many machines (an
   `AUDIENCE.md` and *Goals and non-goals* change)?
4. **Alerts:** where should they reach you (desktop notifications, email,
   a webhook to a chat service), and should they work with no window or
   browser open?
5. **The history:** how long, and how fine, must readings be kept for
   these views (today: every reading for a day, minutes for 30 days,
   hours after), and may it grow to hold events, logs and per-process
   history?
6. **Security and privacy:** who may see the Web GUI and change
   dashboards or alert rules (sign-in, read-only views), and must logs
   and process names stay on the machine?
7. **Relation to Features 16 and 17:** extend them as planned, or revisit
   their design first?

### Options

*To be drawn up once the questions above are answered.*

### Decision

*Waiting on the user.*

### Trade-offs

*To be written with the decision.*

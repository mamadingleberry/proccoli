# Feature 73: Datadog-like monitoring in the Web GUI

Design note: [design/features/feature-73-datadog-like-monitoring-in-the-web-gui.md](../../design/features/feature-73-datadog-like-monitoring-in-the-web-gui.md)

*Open: every question answered; it waits on Feature 16.*

**Asked for (2026-11-30):** "i want to add a feature for the Web UI to be similar to some Datadog functionality. this will need to be a much larger design discussion."

**Goal:** the Web GUI ([Feature 16](feature-16-a-web-gui-hosted-locally.md), and for several machines [Feature 17](feature-17-the-web-gui-for-machines-on.md)) gains some of what a monitoring service such as Datadog offers, chosen in the discussion: for example dashboards you build, a metrics explorer, alerts, and an events timeline laid over the charts.

**Decided (2026-11-30):** Dashboards, Monitors and alerts, Process history and an Events timeline, in that order, for one computer and today's desktop audience. Alerts as GNOME notifications checked by the recorder; the history grows within today's limits; only you, no sign-in, built on Feature 16 (the design note has the decision).

**Depends on:** Feature 16 (the Web GUI itself); Feature 17 for anything across machines.

## Steps

*None until the design discussion settles what to build. Each part chosen will likely be a Feature of its own.*

## Found while doing it

- *Default: nothing yet.*

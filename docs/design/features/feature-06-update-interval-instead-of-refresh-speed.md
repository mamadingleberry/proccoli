# Feature 6: Update Interval instead of Refresh Speed

Plan: [plan/features/feature-06-update-interval-instead-of-refresh-speed.md](../../plan/features/feature-06-update-interval-instead-of-refresh-speed.md)

*✅ Built in v0.3.0. Written after the fact (the standards audit, [Spike 5](../spikes/spike-05-standards-audit.md)): Feature 6 came before design notes; this says how it works now.*

### How it works

- **One setting, `update-interval`:** an enum with the nicks `1-second`, `2-seconds`, `3-seconds`, `5-seconds` and `10-seconds` (default `1-second`). Nothing is faster than once a second: every device, the process scan, the charts and the history follow it, so a faster tick would cost processor time and history rows for changes nobody can read.
- **`core/ticker.py`** turns it into milliseconds: `UPDATE_INTERVALS_MS`, `interval_for(nick)` (unknown nicks: 1 second) and `update_interval_ms(settings)`. Every reader goes through these, never the raw key.
- **The old `refresh-speed` key** stays in the schema only so `settings.migrate()` can carry a choice over once at startup (`REFRESH_SPEED_TO_INTERVAL`: *Very Slow* → 5 seconds, *Slow* → 2 seconds, the rest → 1 second), then reset it, so the migration never runs twice. The Intel tab's own `intel-gpu-top-interval` reads and migrates its old nicks the same way.
- Charts show a time range, not a number of points ([§11](../11-cross-cutting-concerns.md)), so changing the interval changes how many points a chart holds, not how much time it covers.

### Tests

`tests/test_ticker.py` and `tests/test_settings.py` (the nicks, the migration running once).

# Feature 30: Network sidebar graphs scaled to the link speed

Design note: [design/features/feature-30-network-graphs-scaled-to-link-speed.md](../../design/features/feature-30-network-graphs-scaled-to-link-speed.md)

*✅ Built; in v0.7.0.* Ethernet and Wi-Fi sidebar graphs
auto-scale today, so the same traffic looks different minute to minute
and between interfaces. They scale to the interface's link speed
instead, with a small top label, like the percentage graphs.

**Today:** `NetworkSnapshot.link_speed_mbps` comes from
`/sys/class/net/<if>/speed`; Wi-Fi drivers usually report `-1` there.

| Step | Create / change | Test |
|---|---|---|
| F30.1 | Pure `network_scale(link_mbps, peak) -> top`: the link speed when known, else the next step of 1, 10, 100 Mb/s, 1, 10 Gb/s above the peak (never shrinking within the time range) | Unit, table-driven |
| F30.2 | Wi-Fi rate: the current bitrate through `System` (`iw dev <if> link`), when installed; else the stepped scale | Unit with `FakeSystem` |
| F30.3 | The sidebar meter and the page graph use the top, and show it as a label | UI smoke; `shoot.py` network scene |
| F30.4 | README (*Network*), DESIGN §6 | — |

**Done:**

| Step | Done | Test |
|---|---|---|
| F30.1 | `ui/axes.py`: `network_top(link_mbps, peak)`: the link speed in bytes per second, else the smallest of 1, 10, 100 Mb/s, 1, 10, 100 Gb/s holding the peak (the peak over the history shown, so it never shrinks within the range); traffic above a stated speed takes the step above | `LinkSpeedScaleTest` |
| F30.2 | Wi-Fi's bitrate from NetworkManager (`Device.Wireless.Bitrate`, `nm.wifi_bitrate_mbps`) instead of `iw`, which isn't installed by default; injected as `link_rate` beside `connection_name`, asked as often as the name; `link_speed_mbps` is now a float | `WifiBitrateTest`: Wi-Fi gets its bitrate, asked once per name refresh; a wired `/sys` speed wins; NetworkManager's kbit/s in Mb/s, and none when not connected |
| F30.3 | `SidebarSummary.max_value` is the top (with `max_unit` "B/s"); the sidebar meter labels its ends in the user's units (bits when chosen) when axes are on; the Overview card uses the summary's top; the network page's two graphs share it | `test_the_sidebar_summary_is_topped_at_the_link`; the page tests: both page graphs share the sidebar's top |
| F30.4 | User guide (*What it shows*), this file | – |

**Changed while doing it:** `iw` → NetworkManager (already used for the
network's name; no new package).

**Cost:** 5.8 min; 20 model calls; 14,634 output tokens, 24,702 new input tokens, 14,689,524 cached input tokens re-read.

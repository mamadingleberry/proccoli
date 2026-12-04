"""Screenshot harness: renders the main window in several layouts to PNGs.

Run it on the private headless display (``make ui-test`` does this):

    tests/run-headless.sh python3 tests/ui/shoot.py [OUTDIR [SCENE...]] [--real]

Writes OUTDIR/<scene>.png (default OUTDIR: tests/ui/out); with SCENE
names, only those. Demo scenes use
synthetic data. ``--real`` adds scenes of this machine's own devices and
processes; those images show your hardware and process names, so they're
not for sharing. Broadway's screen is 1024×768, the largest scene size.
"""

from __future__ import annotations

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

from proccoli.context import build_context  # noqa: E402
from proccoli.core.profile import Profile, profile_settings  # noqa: E402
from proccoli.core.settings import Settings  # noqa: E402
from mamadingleberry_app.ui.style import ThemeCss  # noqa: E402
from mamadingleberry_app.ui.testing import shots  # noqa: E402
from proccoli.ui.style import add_source_icons, install_css, new_theme  # noqa: E402
from proccoli.ui.window import MainWindow  # noqa: E402

# name: (width, height, page (ID prefix), settings overrides,
# True to open the overlaid sidebar, or a dialog to show)
SCENES = {
    "wide-demo": (1024, 768, "demo", {}, False),
    "wide-overview": (1024, 768, "overview", {}, False),
    "wide-sidebar-hidden": (1024, 768, "demo", {"sidebar-shown": False}, False),
    "wide-sidebar-icons": (1024, 768, "demo", {"sidebar-style": "icons"}, False),
    # a collapsed group: a bar per device
    "sidebar-group-collapsed": (1024, 768, "overview",
                                {"sidebar-collapsed-groups": ["group-gpu"]}, False),
    "narrow-sidebar-icons": (700, 600, "demo", {"sidebar-style": "icons"}, True),
    "portrait-overview": (480, 768, "overview", {}, False),
    # Lightweight Mode's Overview (small charts) and icons-only sidebar.
    "lightweight-overview": (1024, 768, "overview", {"_lightweight": True}, False),
    "wide-progress-meters": (1024, 768, "demo",
                             {"sidebar-meter-type": "progress-bar", "show-graph-grids": True},
                             False),
    "wide-placeholder": (1024, 768, "cpu", {}, False),
    # the graph toolbar with every item, wide and narrow (it scrolls).
    "toolbar-all-items": (1024, 768, "demo", {"show-graph-grids": True}, False),
    "narrow-toolbar": (500, 600, "demo", {}, False),
    # a custom 3-day range (axes in days; the toolbar names it).
    "custom-range-3-days": (1024, 768, "demo", {"graph-time-range": "custom",
                                                "graph-time-range-custom": 3 * 86400,
                                                "show-graph-grids": True}, False),
    # Graph Grid reaches every chart: the Overview cards and sidebar meters too.
    "overview-grids": (1024, 768, "overview", {"show-graph-grids": True}, False),
    "demo-gpu-overview": (1024, 768, "gpu", {"gpu-view": "overview"}, False),
    "demo-gpu-details": (1024, 768, "gpu", {"gpu-view": "details"}, False),
    "demo-gpu-processes": (1024, 768, "gpu", {"gpu-view": "processes"}, False),
    # the demo AMD APU (the second GPU), its Details and Overview tabs.
    "demo-amd-details": (1024, 768, "gpu", {"gpu-view": "details", "_pick": "last"}, False),
    "demo-amd-overview": (1024, 768, "gpu", {"gpu-view": "overview", "_pick": "last"}, False),
    "demo-gpu-details-off": (1024, 768, "gpu", {"gpu-view": "details",
                                                "gpu-details-disabled": ["0000:00:02.0"]},
                             False),
    "narrow-gpu-details": (500, 600, "gpu", {"gpu-view": "details"}, False),
    "narrow-demo": (700, 600, "demo", {}, False),
    "narrow-sidebar-open": (700, 600, "demo", {}, True),
    "minimum": (360, 300, "demo", {}, False),
    # Portrait: graphs capped by width, pairs stacked.
    "portrait-demo": (480, 768, "demo", {}, False),
    "portrait-gpu-details": (480, 768, "gpu", {"gpu-view": "details"}, False),
    "dialog-preferences": (1024, 768, "demo", {}, "preferences"),
    # Each page of Preferences.
    **{f"preferences-{page}": (1024, 768, "demo", {}, f"preferences:{page}")
       for page in ("appearance", "sidebar", "tables", "recording", "devices", "system")},
    "dialog-about": (1024, 768, "demo", {}, "about"),
    "dialog-export": (1024, 768, "demo", {}, "export:all"),
    "dialog-about-details": (1024, 768, "demo", {}, "about:Details"),
    "dialog-about-acknowledgements": (1024, 768, "demo", {}, "about:Acknowledgements"),
    # Lightweight Mode's Preferences: the notice, padlocks on fixed settings.
    "lightweight-preferences": (1024, 768, "overview", {"_lightweight": True}, "preferences"),
    "palette-tango-light": (1024, 768, "gpu", {"palette": "tango", "color-scheme": "light",
                                              "gpu-view": "details"}, False),
    "style-nord-okabe-ito": (1024, 768, "demo", {"color-scheme": "nord",
                                                 "palette": "okabe-ito"}, False),
    "style-high-contrast-light": (1024, 768, "demo", {"color-scheme": "high-contrast-light",
                                                      "palette": "tol-bright"}, False),
    "style-gruvbox-dark": (1024, 768, "demo", {"color-scheme": "gruvbox-dark",
                                               "palette": "gruvbox"}, False),
    "palette-solarized-dark": (1024, 768, "demo", {"palette": "solarized",
                                                   "color-scheme": "dark"}, False),
    # a stretch the history filled in for a time Proccoli wasn't running.
    "offline-light": (1024, 768, "demo", {"_offline": True, "color-scheme": "light"}, False),
    "offline-dark": (1024, 768, "demo", {"_offline": True, "color-scheme": "dark"}, False),
    "offline-nord-dark": (1024, 768, "demo", {"_offline": True, "palette": "nord",
                                              "color-scheme": "dark"}, False),
    "palette-nord-dark-prefs": (1024, 768, "demo", {"palette": "nord", "color-scheme": "dark"},
                                "preferences"),
}
# The documentation's scenes, each shot in the light style
# (``<name>-light``) with a color-blind-safe palette: one picture per idea.
# The scenes whose subject is the look (DOC_PAIRED) are also shot dark and
# shown side by side; the app listing's scenes (STORE_SCENES) are also
# shot dark for the metainfo's dark-style screenshots. A scene may set its
# own style with "_light" and "_dark" overrides.
DOC_PALETTE = "okabe-ito"
DOC_STYLES = {"light": {"color-scheme": "light"}, "dark": {"color-scheme": "dark"}}
LIGHTWEIGHT = {"_lightweight": True}
DOC_PAIRED = {"preferences-appearance"}
STORE_SCENES = {"overview", "gpu-intel-details", "processes", "no-data-striped"}
DOC_SCENES = {
    # the Overview and the sidebar
    "overview": (1024, 768, "overview", {}, False),
    "overview-busiest": (1024, 768, "overview", {"_scroll": "end"}, False),
    "sidebar-icons": (1024, 768, "cpu", {"sidebar-style": "icons"}, False),
    "sidebar-progress-bars": (1024, 768, "memory", {"sidebar-meter-type": "progress-bar"},
                              False),
    "sidebar-group-collapsed": (1024, 768, "group-gpu",
                                {"sidebar-collapsed-groups": ["group-gpu", "group-drive",
                                                              "group-network"]}, False),
    "narrow-sidebar-open": (700, 600, "cpu", {}, True),
    "portrait": (480, 768, "overview", {}, False),
    # each kind of device
    "processor": (1024, 768, "cpu", {}, False),
    "processor-each-core": (1024, 768, "cpu", {"show-logical-cpus": True}, False),
    "memory": (1024, 768, "memory", {}, False),
    "drive": (1024, 768, "drive-nvme0n1", {}, False),
    "drives-group": (1024, 768, "group-drive", {}, False),
    "network": (1024, 768, "net-wlp2s0", {}, False),
    "battery": (1024, 768, "battery", {}, False),
    "bluetooth": (1024, 768, "bluetooth-hci0", {}, False),
    "bluetooth-device": (1024, 768, "bluetooth-hci0-device-", {
        "sidebar-minimized": ["cpu", "memory", "group-gpu", "group-drive", "group-network",
                              "battery-BAT0"],
        "sidebar-collapsed-groups": ["group-gpu", "group-drive", "group-network"],
        "sidebar-collapsed-meters": False}, False),
    "gpu": (1024, 768, "gpu", {"gpu-view": "overview"}, False),
    "gpu-intel-details": (1024, 768, "gpu", {"gpu-view": "details"}, False),
    "gpu-amd-details": (1024, 768, "gpu", {"gpu-view": "details", "_pick": "last"}, False),
    "gpu-processes": (1024, 768, "gpu", {"gpu-view": "processes"}, False),
    "gpus-group": (1024, 768, "group-gpu", {}, False),
    # apps and processes
    "apps": (1024, 768, "apps", {}, False),
    "processes": (1024, 768, "processes", {}, False),
    "app-information": (1024, 768, "apps", {}, "app-info:firefox"),
    "process-information": (1024, 768, "processes", {}, "process-info:9120"),
    "process-options": (1024, 768, "processes", {}, "process-options:9120"),
    # graphs and history
    "toolbar": (1024, 768, "cpu", {"show-graph-grids": True}, False),
    "custom-range": (1024, 768, "memory", {"graph-time-range": "custom",
                                           "graph-time-range-custom": 3 * 86400,
                                           "show-graph-grids": True}, False),
    "no-data-striped": (1024, 768, "cpu", {"_offline": True, "no-data-style": "striped"},
                        False),
    "no-data-labelled": (1024, 768, "cpu", {"_offline": True, "no-data-style": "labelled"},
                         False),
    "export": (1024, 768, "overview", {}, "export:all"),
    # Preferences, each page
    **{f"preferences-{page}": (1024, 768, "overview", {}, f"preferences:{page}")
       for page in ("appearance", "sidebar", "tables", "recording", "devices", "system")},
    # Lightweight Mode beside the full window
    "lightweight-overview": (1024, 768, "overview", LIGHTWEIGHT, False),
    "lightweight-processes": (1024, 768, "processes", {**LIGHTWEIGHT, "sidebar-style": "full"},
                              False),
    "lightweight-preferences": (1024, 768, "overview", LIGHTWEIGHT, "preferences:system"),
    # styles and palettes for accessibility
    "style-high-contrast": (1024, 768, "cpu", {
        "show-logical-cpus": True, "palette": "tol-bright",
        "_light": {"color-scheme": "high-contrast-light"}}, False),
    "palette-tol-vibrant": (1024, 768, "gpu", {"gpu-view": "details",
                                               "palette": "tol-vibrant"}, False),
    "palette-viridis": (1024, 768, "cpu", {"show-logical-cpus": True, "palette": "viridis"},
                        False),
    # help
    "shortcuts": (1024, 768, "overview", {}, "shortcuts"),
    "about": (1024, 768, "overview", {}, "about"),
    "about-troubleshooting": (1024, 768, "overview", {}, "about:Troubleshooting"),
}


def doc_scene_variants() -> dict:
    """``<name>-light`` for every documentation scene, and ``<name>-dark``
    for the paired and the app listing's scenes."""
    out = {}
    for name, (w, h, page, overrides, dialog) in DOC_SCENES.items():
        dark = name in DOC_PAIRED or name in STORE_SCENES
        for style, scheme in DOC_STYLES.items():
            if style == "dark" and not dark:
                continue
            o = {k: v for k, v in overrides.items() if k not in ("_light", "_dark")}
            o = {"palette": DOC_PALETTE, **scheme, **o, **overrides.get(f"_{style}", {})}
            if o.get("_lightweight"):
                # Lightweight Mode uses the desktop's own style: a dark
                # desktop for the dark picture.
                o["_desktop_dark"] = style == "dark"
            out[f"{name}-{style}"] = (w, h, page, o, dialog)
    return out


SCENES.update(doc_scene_variants())

REAL_SCENES = {
    f"real-{page}": (1024, 768, page, {"show-logical-cpus": page == "cpu",
                                       "auth-at-launch": False}, False)
    for page in ("overview", "apps", "processes", "cpu", "memory", "drive", "net", "gpu")
}
# The Processor's total chart: the same area as real-cpu's per-CPU chart.
REAL_SCENES["real-cpu-total"] = (1024, 768, "cpu", {"auth-at-launch": False}, False)
# The last GPU (on a hybrid laptop, the discrete one: NVIDIA's tabs).
REAL_SCENES["real-gpu-last-details"] = (1024, 768, "gpu", {"auth-at-launch": False,
                                                           "_pick": "last",
                                                           "gpu-view": "details"}, False)
REAL_SCENES["real-gpu-last-overview"] = (1024, 768, "gpu", {"auth-at-launch": False,
                                                            "_pick": "last"}, False)
REAL_SCENES["real-lightweight-overview"] = (1024, 768, "overview",
                                            {"auth-at-launch": False, "_lightweight": True},
                                            False)
REAL_SCENES["real-overview-tables"] = (1024, 768, "overview",
                                       {"auth-at-launch": False, "_scroll": "end"}, False)
REAL_SCENES["real-overview-portrait"] = (480, 768, "overview",
                                         {"auth-at-launch": False, "_scroll": "end",
                                          "overview-top-by": "memory"}, False)


def pump(seconds: float) -> None:
    ctx = GLib.MainContext.default()
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        while ctx.pending():
            ctx.iteration(False)
        time.sleep(0.01)


# How long a scene may take to paint. A window that missed its frame is
# asked to draw again meanwhile (the library's snapshot), so this is a
# safety net for a very slow machine, not the usual wait.
PAINT_TIMEOUT = 20.0


def shoot_settled(win: Gtk.Window, ticker, path: str, widget=None,
                  timeout: float = PAINT_TIMEOUT) -> bool:
    """Stop the readings, let the window lay itself out, then save it (or
    ``widget``) to ``path``.

    Each reading changes the window, and a changed window needs a new
    layout; GTK draws nothing while one is waiting. The headless display
    draws about one frame a second (slower on a busy machine), so with
    several readings a second a layout is nearly always waiting when the
    shot is taken. Stopping them first leaves the window still."""
    ticker.stop()
    win.get_frame_clock().request_phase(Gdk.FrameClockPhase.LAYOUT)
    pump(1.5)
    return shots.snapshot(widget or win, path, timeout=timeout)


def add_earlier_run(ctx) -> None:
    """What the history database would put in front of the demo's graphs:
    an earlier run, then a stretch Proccoli wasn't running."""
    import math
    for monitor in ctx.devices.monitors():
        h = monitor.history
        room = h.room()
        if room < 10 or not h.times:
            continue
        step = h.step_s or 1.0
        times = [h.times[0] - step * k for k in range(room, 0, -1)]
        recorded = room * 2 // 5
        values = {name: [40 + 25 * math.sin(i / 4) if i < recorded else None
                         for i in range(room)] for name, _unit in h.keys()}
        h.backfill(times, values, [i >= recorded for i in range(room)])


def shoot(app: Adw.Application, name: str, scene, outdir: str, real: bool = False) -> bool:
    width, height, page, overrides, sidebar_open = scene
    overrides = dict(overrides)
    scroll_end = overrides.pop("_scroll", None) == "end"   # shoot the bottom of the page
    pick_last = overrides.pop("_pick", None) == "last"     # e.g. a second GPU
    offline = overrides.pop("_offline", False)             # an earlier run, then a gap
    lightweight = overrides.pop("_lightweight", False)     # Lightweight Mode's profile
    desktop_dark = overrides.pop("_desktop_dark", False)   # the desktop's own style is dark
    if offline:
        overrides.setdefault("graph-time-range", "2-minutes")
    settings = Settings.for_tests({"graph-time-range": "30-seconds", **overrides})
    if lightweight:
        settings = profile_settings(settings, Profile.lightweight())
    # Demo scenes never touch the system; --real ones use the real services,
    # minus the privileged helper (nothing here should prompt).
    ctx = build_context(settings, demo=not real, helper_command=None)
    ctx.theme = new_theme(settings, Adw.StyleManager.get_default())   # as Application does
    if desktop_dark:
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    theme_css = ThemeCss(ctx.theme)
    ctx.start()
    ticker = ctx.ticker
    if not real:
        # Demo scenes tick 4 times a second so a stretch of graph draws in
        # a few seconds (faster than any Update Interval; screenshots only).
        # Real processes need 1 s samples: at 250 ms most use under a tick.
        ticker.set_interval(250)
    win = MainWindow(app, ctx)
    win.set_default_size(width, height)
    order = win.sidebar.order()
    if not any(i.startswith(page) for i in order):
        ticker.tick_now()           # entries that come with the first reading
        order = win.sidebar.order()
    matches = [page] if page in order and not pick_last else \
        [i for i in order if i.startswith(page)]
    win.select_page(matches[-1] if pick_last else matches[0])
    win.present()
    ticker.start()
    pump(6.0)                       # let the demo draw a stretch of graph
    if offline:
        add_earlier_run(ctx)
    if sidebar_open is True:
        win.split_view.set_show_sidebar(True)
        pump(0.6)                   # overlay animation
    elif sidebar_open:              # a dialog's name
        from proccoli.devices.base import DeviceKind
        from proccoli.ui.dialogs.about import about_dialog
        from proccoli.ui.dialogs.preferences import PreferencesDialog
        kind, _, prefs_page = sidebar_open.partition(":")
        if kind == "preferences":
            dialog = PreferencesDialog(settings, ctx.devices.monitors(DeviceKind.GPU), ctx.theme)
        elif kind == "app-info":
            from proccoli.ui.dialogs.info import AppInfoDialog
            dialog = AppInfoDialog(ctx.processes, settings, ctx.grouper, prefs_page)
            prefs_page = ""
        elif kind == "process-info":
            from proccoli.ui.dialogs.info import ProcessInfoDialog
            dialog = ProcessInfoDialog(ctx.processes, settings, int(prefs_page))
            prefs_page = ""
        elif kind == "process-options":
            from proccoli.ui.dialogs.process_options import ProcessOptionsDialog
            process = ctx.processes.processes[int(prefs_page)]
            dialog = ProcessOptionsDialog(process, ctx.system, ctx.actions, settings,
                                          ctx.processes.cpu_count())
            prefs_page = ""
        elif kind == "shortcuts":
            from proccoli.ui.dialogs.about import shortcuts_dialog
            dialog = shortcuts_dialog()
        elif kind == "export":      # made-up sizes: demo mode saves no history
            from proccoli.core.history_export import Estimate, ExportScope
            from proccoli.ui.export import ExportDialog
            dialog = ExportDialog(lambda scope, db: Estimate(
                {"session": 3_600, "hour": 3_600, "day": 86_400, "week": 20_160}.get(
                    scope.value, 31_000) * 12, (91_000_000 if db else 0) + 4_100_000, 3),
                lambda choice: None)
            if prefs_page == "all":
                dialog.scope_row.set_selected(list(ExportScope).index(ExportScope.ALL))
        else:                       # as the app builds it, with notes and details
            from proccoli import __version__
            from proccoli.ui import about_text
            from proccoli.ui.dialogs.about import about_facts
            from pathlib import Path
            notes = about_text.read_release_notes(__version__, about_text.metainfo_candidates(
                Path(HERE).parents[1] / "src" / "proccoli"))
            dialog = about_dialog(about_text.debug_info(about_facts("Full", "your own")), notes)
        if prefs_page and kind == "preferences":
            dialog.set_visible_page(dialog.pages[prefs_page])
        if isinstance(dialog, Gtk.Window):     # the shortcuts window before libadwaita 1.8
            dialog.set_transient_for(win)
            dialog.present()
        else:
            dialog.present(win)
        pump(0.8)
        if prefs_page and kind == "about":          # open one of its pages
            def widgets(w):
                child = w.get_first_child()
                while child is not None:
                    yield child
                    yield from widgets(child)
                    child = child.get_next_sibling()
            row = next(w for w in widgets(dialog) if isinstance(w, Adw.ActionRow)
                       and w.get_title().replace("_", "") == prefs_page)
            # Its rows push their page through the navigation.push action.
            row.activate_action(row.get_action_name(), row.get_action_target_value())
            pump(1.0)
    shown = dialog if sidebar_open not in (True, False) else None
    # Headless Broadway produces about one frame per second (no browser is
    # connected), and list views re-bind their rows only during a frame's
    # layout, so table rows in these images can lag behind the data (the
    # Processes scene often shows its first sort). Graphs are drawn at
    # snapshot time and are current. test_ui_tables checks the real wiring.
    if scroll_end:
        visible = win.page(win.visible_page_id())
        adj = visible.scroller.get_vadjustment()
        adj.set_value(adj.get_upper() - adj.get_page_size())
    path = os.path.join(outdir, f"{name}.png")
    clock = win.get_frame_clock()
    frames = clock.get_frame_counter() if clock else 0
    ok = shoot_settled(win, ticker, path, shown)
    # When nothing was painted, say what the window was doing meanwhile.
    why = "" if ok else (
        f": nothing painted in {PAINT_TIMEOUT:.0f} s (mapped: {win.get_mapped()}, "
        f"frames drawn while waiting: {clock.get_frame_counter() - frames if clock else '?'})")
    size = f"{win.get_width()}×{win.get_height()}"
    ctx.stop()
    win.close()
    win.destroy()
    theme_css.shutdown()
    ctx.theme.shutdown()
    if desktop_dark:
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.DEFAULT)
    print(f"{'ok  ' if ok else 'FAIL'} {name} ({size}){why}", flush=True)
    return ok


def doc_names() -> list[str]:
    """Every image the documentation uses (without .png)."""
    import browser_shot
    import terminal_shot
    return (sorted(doc_scene_variants()) + sorted(terminal_shot.doc_names())
            + sorted(browser_shot.doc_names()))


def main() -> int:
    if "--doc-names" in sys.argv:
        print("\n".join(doc_names()))
        return 0
    args = [a for a in sys.argv[1:] if a != "--real"]
    real = "--real" in sys.argv
    outdir = args[0] if args else os.path.join(HERE, "out")
    os.makedirs(outdir, exist_ok=True)
    Adw.init()
    install_css()
    add_source_icons()
    app = Adw.Application(flags=Gio.ApplicationFlags.NON_UNIQUE)
    app.register(None)
    app.hold()
    for name in ("about", "preferences", "shortcuts"):   # as Application has them
        app.add_action(Gio.SimpleAction.new(name, None))
    only = set(args[1:])
    results = [shoot(app, name, scene, outdir) for name, scene in SCENES.items()
               if not only or name in only]
    if real:
        results += [shoot(app, name, scene, outdir, real=True)
                    for name, scene in REAL_SCENES.items() if not only or name in only]
    import terminal_shot                  # proccoli --watch, drawn without a terminal
    results += [terminal_shot.shoot(name, outdir) for name in terminal_shot.SCENES
                if not only or name in only]
    import browser_shot                   # proccoli --web, in Firefox without a window
    results += [browser_shot.shoot(name, outdir) for name in browser_shot.SCENES
                if not only or name in only]
    print(f"screenshots in {outdir}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

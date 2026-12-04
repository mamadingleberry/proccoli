# 4. Architecture overview

```mermaid
flowchart TB
    subgraph Root["Composition root (proccoli.context)"]
        Ctx["build_context() → AppContext"]
    end
    subgraph UI["UI layer (proccoli.ui)"]
        Window[MainWindow] --> Sidebar[StackSidebar]
        Window --> Stack["Gtk.Stack of PageContainers"]
        Window --> Factory[PageFactory]
        Factory --> DevicePages["DevicePage subclasses<br/>CpuPage · MemoryPage · DrivePage · NetworkPage · BatteryPage"]
        Factory --> GpuPages["GpuPage<br/>Overview + DetailHost tabs"]
        Window --> Tables["TablePage subclasses<br/>AppsPage · ProcessesPage"]
        Tables --> Dialogs["Dialogs: info · process options"]
        App[Application] --> Prefs["Preferences · About · Shortcuts"]
    end
    subgraph Domain["Domain layer"]
        DM["DeviceSource<br/>DeviceManager (the recorder) ·<br/>RemoteDeviceManager (the window)"] --> Monitors["Monitor subclasses"]
        DM --> GpuCtl[GpuController]
        GpuCtl --> Registry[GpuBackendRegistry] --> Backends["GpuBackend strategies<br/>SUMMARY + DETAIL roles"]
        PM[ProcessMonitor]
        Actions[ProcessActions] --> Helper[PrivilegedHelper]
        Grouper[AppGrouper]
    end
    subgraph Core["Core layer (proccoli.core)"]
        Ticker
        Settings
        System["System (OS services)"]
        SysRoot["SysRoot (/proc, /sys)"]
        History
        Units
    end
    Ctx --> DM & PM & Actions & Grouper & Ticker & System & SysRoot
    App --> Ctx
    Window --> Ctx
    Monitors & Backends & PM --> SysRoot
    Backends & PM & Actions & Helper --> System
```

**Dependency rule:** UI → Domain → Core, and never the other way. Domain
objects tell the UI about changes through GObject signals (`device-added`,
`updated`, `detail-changed`, `elevated-io`). They never import Gtk at module
level, which `tests/test_static.py` enforces. The exceptions are the views
that ship with a detail backend (`DetailBackend.create_views()` and the
Intel backend's `views.py`, `clients.py`, the NVIDIA `views.py`). They're
imported lazily, so the domain stays testable without a display.

**Views of the whole:** [DESIGN_UML.md](DESIGN_UML.md) (programs,
packages, classes), [DESIGN_DB.md](DESIGN_DB.md) (the history and other
files), [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md) (colors, styles, the logo),
[DESIGN_API.md](DESIGN_API.md) (the interfaces others script against) and
[DESIGN_SECURITY.md](DESIGN_SECURITY.md) (rights and threats).

## 4.1 Package layout

```
proccoli/
├── README.md  CLAUDE.md  VOICE.md  AUDIENCE.md  SECURITY.md  LICENSE  Makefile
├── docs/       DESIGN.md  PLAN.md (indexes)  design/ (the DESIGN_*.md overviews, sections, features/, bugs/)
│               plan/ (features/, bugs/, releases/, archive/milestones/)
├── .claude/skills/proccoli-engineer/      # how to change Proccoli; uses the software-engineering
│                                          # plugin's skills (../mamadingleberry-claude-skills)
├── src/proccoli/
│   ├── __init__.py            # APP_ID, APP_NAME, version, icon names (the only place)
│   ├── __main__.py  app.py    # Application: actions, dialogs; asks context.py for services
│   ├── context.py             # the composition root (§4.2): the window's and the recorder's
│   ├── metrics.py             # proccoli, the background recorder (Feature 13's design; no Gtk)
│   ├── metrics_service.py     # its D-Bus service: every reading, for the window (Feature 19's design)
│   ├── metrics_bus.py         # the recorder's bus name, object path and interface, for its clients
│   ├── watch/      client.py  state.py  logs.py  journal.py  render.py  terminal.py   # proccoli --watch (Feature 40)
│   ├── web/        access.py  api.py  opener.py  run.py  server.py  static/   # proccoli --web (Feature 16)
│   │               guide.py  markdown.py    # the user guide at /guide/, the window's Help (Feature 75)
│   ├── protocol/   messages.py  reader.py   # the documented readings messages (PROTOCOL.md, Feature 43)
│   ├── client/     recorder.py  transports.py   # RecorderClient: every reader's link to the recorder (Feature 44)
│   ├── core/       system.py  settings.py
│   │               pciids.py  runner.py  privileged.py
│   │               trust.py
│   │               logs.py                # each program's log file and logger, on the library's
│   │                                      # applog, runtime and watchdog (Features 21, 82)
│   │                   # from mamadingleberry_app.core instead (Feature 82): sysroot, connections,
│   │                   # textsafe, jsonstream, ticker, units, applog, runtime, watchdog; styles, palette (Feature 83);
│   │                   # table_diff (one splice per refresh, Bug 22), reorder, time_range (Feature 9), history (Feature 84);
│   │                   # settings.py is the library's Settings on Proccoli's schema, plus migrate()
│   │               history_db.py  history_store.py  history_export.py   # Feature 2's design
│   │                                      # (history_store names a GPU Details reading: DETAIL_PREFIX)
│   │               machine_info.py                                       # Feature 14's design
│   │               history_lock.py  background.py                        # Feature 13's design
│   │               profile.py                                            # Feature 1's design
│   ├── devices/    base.py  source.py  manager.py  cpu.py  memory.py  drive.py  network.py  nm.py
│   │               battery.py  demo.py  snapshot_codec.py (Feature 19's design)
│   │               remote.py (the window's layer on client/)  remote_monitors.py (its monitors)
│   │               from_protocol.py (the window's snapshots from protocol messages, Feature 43)
│   │               demo_machine.py (--demo's made-up computer: DemoRoot, demo_system; Feature 66)
│   ├── gpu/        info.py  backend.py  registry.py  detect.py  controller.py  fdinfo.py
│   │               generic_drm.py
│   │               intel_gpu_top/  backend.py  history.py  views.py  labels.py  clients.py
│   │               nvidia/         query.py  backend.py  views.py
│   │               amdgpu/         metrics.py  sensors.py  backend.py  views.py   # §7.5
│   ├── processes/  model.py  monitor.py  apps.py  actions.py  top.py
│   ├── helper/     proccoli_helper.py    # installed as libexec/proccoli/proccoli-helper (root)
│   └── ui/         window.py  window_state.py  navigation_controller.py  page.py  style.py
│                   sidebar.py  sidebar_arrangement.py  sidebar_row_menu.py   # the sidebar's parts (Feature 21)
│                   columns.py    # a table's columns
│                   elevation.py  sidebar_fields.py
│                   sidebar_visibility.py  sidebar_style.py  shortcuts.py  series_visibility.py
│                   export.py  summaries.py  lazy.py  toolbar_items.py   # Feature 12's design;
│                   # lazy keeps StubPage, toolbar_items Proccoli's items (Feature 84)
│                   about_text.py # what About Proccoli says (Feature 60)
│                   sections.py   # which section a device goes in; totals (Feature 56)
│                   # from mamadingleberry_app.ui instead (Feature 83): cursor (the hand cursor, Feature 62), compat, theme;
│                   # hover, layout, axes (Feature 84; axes' tick arithmetic is core.axes), chart_settings;
│                   # style.py loads the library's widget CSS (ui.widgets.CSS) and theme (ThemeCss)
│       ├── widgets/  app_icon.py  top_table.py
│       │             detail_charts.py
│       │             # from mamadingleberry_app.ui.widgets instead (Feature 84): info_row,
│       │             # double_graph_box, range_editor, reorderable, legend, legend_chart, meter,
│       │             # graph (its drawing helpers in graph_paint), graph_hover, graph_box,
│       │             # section (Section, ListSection, CardSection, SectionGrid: Feature 56),
│       │             # chart_card, chart_grid, graph_toolbar (Feature 12's design)
│       ├── pages/    device.py  table.py  factory.py  cpu.py  memory.py  drive.py  network.py
│       │             battery.py  gpu.py  apps.py  processes.py  demo.py  overview.py  error.py
│       ├── preferences_layout.py  (which page, group and order each setting has)
│       └── dialogs/  info.py  process_options.py  preferences.py  about.py  launch_auth.py
│                     preferences_rows.py  preferences_appearance.py      # Preferences' parts
│                     preferences_history.py  preferences_system.py       # (Feature 21)
│                     record_from_boot.py  (asked once: record from boot?)
├── data/       .desktop  .metainfo.xml  .gschema.xml  .policy  proccoli.service  icons/hicolor/...  man/
├── packaging/  install.sh  build-deb.sh  split.py (which install each file is in, Feature 15's design)
│               make-logo.py  render-icons.py  make-man.py (the man pages, Feature 65)
├── tests/      helpers.py (FakeRoot, FakeSystem, make_context, pump, resize_window)  fixtures/  test_*.py
│               ui/shoot.py (screenshots)  ui/terminal_shot.py (--watch pictures)  ui/perf.py (CPU use)
│               ui/dialog_memory.py  run-headless.sh
└── tools/software-engineering/  run_quiet.py (make test / check: one line, or the failures;
                               copied from the plugin by vendor.py)  MANIFEST
```

## 4.2 Dependency injection: the composition root

Everything is wired by hand in one place, `context.build_context()`, which
returns an `AppContext`. Nothing else creates services, and no module reaches
for the operating system on its own. The background recorder (Feature 13,
[Feature 13's design](features/feature-13-record-the-history-in-the-background.md)) has its own, smaller root in the same module,
`build_metrics_context()` → `MetricsContext` (settings, ticker, system,
sysroot, devices, profile): the same discoverers, no process monitor,
icons, helper or UI.

```mermaid
classDiagram
    direction LR
    class AppContext {
        <<dataclass>>
        +settings: Settings
        +ticker: Ticker
        +system: System
        +sysroot: SysRoot
        +pci: PciIds
        +devices: DeviceManager|None
        +processes: ProcessMonitor|None
        +actions: ProcessActions
        +grouper: AppGrouper
        +app_icons: AppIconLookup
        +helper: PrivilegedHelper|None
        +demo: bool
        +pages: PageFactory|None
        +theme: Theme|None
        +perf_log: PerformanceLog
        +start()
        +stop()
    }
    class build_context {
        <<function>>
        settings, demo, demo_computer, system?, sysroot?, pci?, ticker?, helper_command?, connection_name?, gpu_registry?
    }
    class Application {
        +context_factory(settings, demo) AppContext
        +ctx: AppContext
    }
    class MainWindow {
        +MainWindow(app, ctx)
    }
    build_context ..> AppContext : creates
    Application ..> build_context : default factory
    Application o-- AppContext
    MainWindow ..> AppContext : reads services
```

- **Seams:**
  - `SysRoot`: every `/proc` and `/sys` read.
  - `System`: everything else that touches the OS ([§5](05-core-layer.md)).
  - `Settings.for_tests()`: in-memory settings.
  - `Ticker`: injectable timer and clock.
  - `PageFactory`: which page shows which device kind.
  - `GpuBackendRegistry` (`build_context(gpu_registry=...)`): which GPU
    backends exist.
  - `Application(context_factory=...)`: the whole graph.
  - `Theme(settings, style_manager)`: the look ([§9.3](09.3-appearance.md)), the library's
    `mamadingleberry_app.ui.theme`. `Application` builds it with `style.new_theme()` (a color
    rule for each sidebar entry) and `Adw.StyleManager.get_default()`; tests pass a fake.
- **Demo mode** uses the same seams: `build_context(demo=True)` gives the
  real readers a made-up computer, `DemoRoot` (a `SysRoot` computed in
  memory from a clock) and `demo_system()` (a `System` with made-up users
  and apps that refuses every process action), and no helper, so every
  page works and nothing real is read or touched
  ([Feature 66](features/feature-66-demo-mode-shows-every-page.md)).
- **Tests** build the real graph with fakes: `tests/helpers.make_context()`
  passes `FakeSystem`, a fixture `SysRoot`, test settings, the test `pci.ids`,
  no helper and no NetworkManager.
- **Enforcement:** `tests/test_static.py` fails if a module outside the
  allowed set calls `os.kill`, `shutil.which`, `subprocess`, `pwd` and
  similar directly, or if a domain module imports Gtk.

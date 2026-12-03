# Proccoli: high-level UML

The overview to open first: the two programs, the packages, and the main
classes. Each section file has the detail ([§4](04-architecture-overview.md)
architecture, [§5](05-core-layer.md) core, [§6](06-devices-layer-monitors-and-snapshots.md)
devices, [§7](07-the-gpu-carve-out.md) GPU, [§9](09-ui-layer.md) UI,
[§10](10-runtime-flow.md) runtime). The database is in
[DESIGN_DB.md](DESIGN_DB.md).

**Keep it current:** a change that adds, removes or renames a program, a
package, a class shown here, or a link between them updates this file
in the same change.

## Deployment: two programs, two packages, four clients of the recorder

```mermaid
flowchart LR
    subgraph User["The user's session"]
        subgraph Rec["proccoli (package proccoli)<br/>systemd user service"]
            Collector --> Store["HistoryStore (writer)"]
            Collector --> Svc["MetricsService<br/>D-Bus: APP_ID.Metrics"]
        end
        subgraph Win["proccoli-gui (package proccoli-gui)"]
            RDM["RemoteDeviceManager<br/>on RecorderClient"] --> UI["MainWindow and pages"]
            RStore["HistoryStore (read-only)"] --> UI
            PM["ProcessMonitor"] --> UI
        end
        subgraph Watch["proccoli --watch (package proccoli, a terminal)"]
            WC["WatchClient<br/>on RecorderClient"] --> WS["WatchState"] --> Term["render · Terminal (curses)"]
            WPM["ProcessMonitor"] --> WS
            LF["LogFollower"] --> WS
            JF["JournalFollower"] --> WS
        end
        subgraph Web["proccoli --web (package proccoli)<br/>proccoli-web.socket on 127.0.0.1, exits when idle"]
            WWC["WatchClient on RecorderClient<br/>(protocol messages)"] --> WSrv["WebServer (libsoup) · Gate"]
            WDB["HistoryDb (read-only)"] --> WSrv
            WebPM["ProcessMonitor"] --> WSrv
        end
        WSrv -- "HTTP: page, /api/*, SSE" --> Browser["A browser on this computer"]
        Svc -- "Message (readings, device-added/removed)" --> WWC
        Svc -- "Readings, DeviceAdded/Removed (signals)" --> RDM
        RDM -- "Describe(), Listen(), Flush(),<br/>AttachDetail(id, fd): a source started after the password" --> Svc
        Svc -- "Message (readings, device-added/removed)" --> WC
        WC -- "Describe(), Listen()" --> Svc
    end
    subgraph Machine["The machine (optional, Feature 25)"]
        MRec["proccoli --system<br/>proccoli-system.service, User=proccoli"]
        MConf[("/etc/proccoli/recorder.conf")] --> MRec
        MRec --> MDB[("history.sqlite3<br/>/var/lib/proccoli, 0640, group proccoli")]
    end
    MRec -- "system bus: Readings to subscribers in the proccoli group" --> RDM
    MRec -. "appears: the person's recorder leaves" .-> Collector
    MDB --> RStore
    DB -. "earlier: before the machine's history" .-> RStore
    Sys[("/proc, /sys,<br/>GPU tools")] --> Collector
    Sys --> PM
    Sys --> WPM
    Logs[("proccoli.log · proccoli-gui.log<br/>$XDG_STATE_HOME/proccoli")] --> LF
    Journal[("systemd journal<br/>journalctl --follow")] -- "systemd's lines about proccoli.service" --> JF
    Store --> DB[("history.sqlite3<br/>$XDG_STATE_HOME/proccoli")]
    DB --> RStore
    UI -. "pkexec" .-> Helper["proccoli-helper (root)"]
```

The recorder reads every device; the window reads processes itself (they
change too fast and are too many to send) and everything else from the
recorder and the history. `proccoli --watch` is the terminal's view of
the same: the recorder's readings over D-Bus, the processes read itself
(only while its Processes tab shows), the two log files, and systemd's
own lines about the recorder's service from the journal; with
`--plain` or into a pipe, a line per update instead
([Feature 40](features/feature-40-a-terminal-watch-view.md)).
`proccoli --web` is the browser's: started by its socket on the first
request, it passes the recorder's readings on to the page unread, reads
the history file read-only and the processes itself, and leaves after 5
minutes with nobody looking
([Feature 16](features/feature-16-a-web-gui-hosted-locally.md)).

## Packages and layers

```mermaid
flowchart TB
    subgraph gui["proccoli-gui"]
        app["app.py · ui/ · ui/pages · ui/widgets · ui/dialogs"]
    end
    subgraph metrics["proccoli (no Gtk)"]
        rec["metrics.py · metrics_service.py"]
        watch["watch/ (proccoli --watch)"]
        web["web/ (proccoli --web) · web/static/"]
        procs["processes/"]
        ctx["context.py (composition roots)"]
        dev["devices/ · gpu/"]
        core["core/ (SysRoot, System, Settings, Ticker,<br/>HistoryDb, HistoryStore, Units)"]
        helper["helper/"]
    end
    app --> ctx & dev & procs & core
    rec --> ctx --> dev --> core
    rec --> watch --> procs
    rec --> web --> watch
    web --> procs
    procs --> core
```

UI → Domain → Core, never back. Nothing in the `proccoli` package imports
Gtk or the GUI (`tests/test_static.py`, `InstallSplitTest`).

## Main classes

```mermaid
classDiagram
    direction TB
    class AppContext { settings; ticker; system; sysroot; devices; processes; actions; grouper; theme }
    class MetricsContext { settings; ticker; system; sysroot; devices }
    class DeviceSource { <<abstract>> device-added; device-removed; refresh(now); flush(then) }
    class DeviceManager
    class RemoteDeviceManager
    class RecorderClient { start(); stop(); reconnect(); call(method) }
    class Transport { <<interface>> open; watch; listen; call }
    class DBusTransport { session or system bus }
    class WatchClient
    class Monitor { <<abstract>> sample(now); updated; history }
    class GpuController
    class GpuBackend { <<strategy>> SUMMARY / DETAIL roles }
    class HistoryStore { record; backfill; housekeeping }
    class HistoryDb { SQL only }
    class MetricsService { Devices(); Subscribe(); Flush(); Readings; Describe(); Listen(); Message }
    class Collector
    class MainWindow
    class NavigationController { back; forward; mouse buttons; Go To }
    class PageFactory
    class DevicePage
    class OverviewPage
    class GroupPage { a sidebar group: cards per device, totals }
    class AdapterDevices { follows each Bluetooth adapter's devices }
    class BluetoothDevicePage { one connected device, beneath its adapter }
    class ChartCard
    class Section { a titled block: List, Card or Chart body }
    class SectionGrid { the Overview's blocks, small ones side by side }
    DeviceSource <|-- DeviceManager
    DeviceSource <|-- RemoteDeviceManager
    DeviceSource o-- Monitor
    Monitor <|-- GpuController
    GpuController o-- GpuBackend
    HistoryStore --> HistoryDb
    HistoryStore ..> DeviceSource : follows updated
    Collector --> MetricsContext
    Collector --> HistoryStore
    Collector --> MetricsService
    MetricsService ..> DeviceManager : reads monitors
    RemoteDeviceManager *-- RecorderClient
    WatchClient *-- RecorderClient
    RecorderClient o-- Transport
    Transport <|-- DBusTransport
    DBusTransport ..> MetricsService : D-Bus
    AppContext o-- RemoteDeviceManager
    MainWindow --> AppContext
    MainWindow --> PageFactory
    MainWindow *-- NavigationController
    PageFactory ..> DevicePage : builds
    OverviewPage <|-- GroupPage
    MainWindow ..> GroupPage : one per grouped kind with a device
    DevicePage o-- ChartCard
    DevicePage o-- Section : ListSection per group of graphs
    OverviewPage o-- SectionGrid
    SectionGrid o-- Section : CardSection
    DevicePage ..> Monitor : shows
    DevicePage <|-- BluetoothDevicePage
    MainWindow *-- AdapterDevices
    AdapterDevices ..> BluetoothDevicePage : adds and removes
    BluetoothDevicePage ..> Monitor : the adapter's, filtered to its key
```

## Classes made of parts

Some big classes are made of parts, each its own class and module, so
each can be read and tested on its own (Feature 21). The callers see one
object.

```mermaid
classDiagram
    direction LR
    class System
    System --|> Programs
    System --|> Locks
    System --|> ProcessControl
    System --|> ChildProcesses
    System --|> AppLauncher
    System --|> OldExtension
    System --|> Disks
    System --|> Bluetooth : BlueZ's object tree, an adapter's counters
    AppLauncher --|> SessionBus
    Bluetooth --|> SessionBus
    class StackSidebar
    StackSidebar --|> SidebarArrangement : order, minimised, hidden details
    StackSidebar --|> SidebarRowMenu : menu, keys, drag and drop
    class PreferencesDialog
    PreferencesDialog --|> RowBuilders
    PreferencesDialog --|> AppearanceRows
    PreferencesDialog --|> HistoryRows
    PreferencesDialog --|> SystemRows
    class Graph { AXES: PaneAxes or SidebarAxes }
    Graph *-- GraphHover : readout
    class TablePage
    TablePage *-- ColumnSet
    class Runtime { file log; watchdog; exception hook }
```


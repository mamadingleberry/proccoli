"""Apps page: running apps, each the sum of its processes."""

from __future__ import annotations

from mamadingleberry_app.core.units import Base, format_bytes, format_percent, format_rate
from ...processes.apps import App, AppGrouper
from ...processes.monitor import ProcessMonitor
from ..dialogs.info import AppInfoDialog
from ..page import PageKind
from .table import Column, TablePage

def _cols(settings) -> list[Column]:
    base = lambda: Base(settings.get("base"))  # noqa: E731
    size = lambda v: format_bytes(v, base())   # noqa: E731
    rate = lambda v: format_rate(v, base())    # noqa: E731
    s = "apps-show-"
    return [
        Column("name", "App", lambda a: a.name.lower(), lambda a: a.name, numeric=False,
               expand=True, width=240, icon=lambda a: a.icon),
        Column("memory", "Memory", lambda a: a.memory, lambda a: size(a.memory), f"{s}memory"),
        Column("cpu", "Processor", lambda a: a.cpu, lambda a: format_percent(a.cpu), f"{s}cpu"),
        Column("drive-read-speed", "Drive Read", lambda a: a.read_bps,
               lambda a: rate(a.read_bps), f"{s}drive-read-speed"),
        Column("drive-read-total", "Drive Read Total", lambda a: a.read_total,
               lambda a: size(a.read_total), f"{s}drive-read-total"),
        Column("drive-write-speed", "Drive Write", lambda a: a.write_bps,
               lambda a: rate(a.write_bps), f"{s}drive-write-speed"),
        Column("drive-write-total", "Drive Write Total", lambda a: a.write_total,
               lambda a: size(a.write_total), f"{s}drive-write-total"),
        Column("gpu", "GPU", lambda a: a.gpu, lambda a: format_percent(a.gpu), f"{s}gpu"),
        Column("gpu-memory", "Video Memory", lambda a: a.vram, lambda a: size(a.vram),
               f"{s}gpu-memory"),
        Column("encoder", "Video Encoder", lambda a: a.encode,
               lambda a: format_percent(a.encode), f"{s}encoder"),
        Column("decoder", "Video Decoder", lambda a: a.decode,
               lambda a: format_percent(a.decode), f"{s}decoder"),
        Column("swap", "Swap", lambda a: a.swap, lambda a: size(a.swap), f"{s}swap"),
        Column("combined-memory", "Combined Memory", lambda a: a.combined_memory,
               lambda a: size(a.combined_memory), f"{s}combined-memory"),
    ]


class AppsPage(TablePage):
    SORT_KEY = "apps"
    NOUN = "App"

    def __init__(self, monitor: ProcessMonitor, settings, grouper: AppGrouper,
                 actions) -> None:
        self.COLUMNS = _cols(settings)
        self.grouper = grouper
        super().__init__("apps", PageKind.APPS, "Apps", "view-app-grid-symbolic", settings,
                         monitor, actions)
        self.refresh()

    def search_text(self, a: App) -> str:
        return f"{a.name} {a.id} {a.description}"

    def items(self) -> dict:
        return self.grouper.group(self.monitor.processes.values())

    def info_dialog(self, item):
        return AppInfoDialog(self.monitor, self.settings, self.grouper, item.id)

    def targets(self, selected: list) -> list[tuple[int, str]]:
        """Every process of the selected apps, named after their app (so a
        message reads "Ended Firefox", not "Ended 14 processes")."""
        return [(pid, a.name) for a in selected for pid in a.pids]

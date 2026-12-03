"""The window's monitors for devices the recorder reads.

``RemoteMonitor`` has the ``Monitor`` interface, and ``RemoteGpuController``
the ``GpuController`` one the GPU page uses, so pages, the sidebar and the
Overview don't change. Each is built from what the recorder says of a
device (``monitor_for``) and fed each of its readings, in the documented
form (``feed_message``, through ``from_protocol``) or the old one
(``feed``, through ``snapshot_codec``); a running GPU detail source is
stood in for by ``RemoteDetailBackend``. ``devices.remote`` keeps them
connected to the recorder. Display-free.
"""

from __future__ import annotations

import dataclasses
import logging
from typing import Callable, Optional

from gi.repository import GObject

from mamadingleberry_app.core.history import History
from mamadingleberry_app.core.ticker import graph_plan
from ..gpu.backend import GpuProcessUsage, GpuSummary
from ..gpu.controller import DetailState
from ..protocol import messages
from . import from_protocol, snapshot_codec
from .base import DeviceInfo, DeviceKind, FailedMonitor, Monitor

log = logging.getLogger(__name__)


def detail_classes() -> dict:
    """The detail sources whose views the window shows from the
    collector's readings."""
    from ..gpu.amdgpu.backend import AmdgpuBackend
    from ..gpu.intel_gpu_top.backend import IntelGpuTopBackend
    from ..gpu.nvidia.backend import NvidiaBackend
    return {c.id: c for c in (AmdgpuBackend, NvidiaBackend, IntelGpuTopBackend)}


def described_of(device: dict) -> dict:
    """What the old ``Devices()`` said of a device, from its documented
    form: the protocol's fields and the rest Proccoli's window reads
    (``messages.INTERNAL``)."""
    internal = device.get(messages.INTERNAL)
    return {**{k: device.get(k, "") for k in messages.DEVICE_FIELDS},
            **({"failed": device["failed"]} if "failed" in device else {}),
            **(internal if isinstance(internal, dict) else {})}


def device_info_of(data: dict) -> DeviceInfo:
    return DeviceInfo(data["id"], DeviceKind(data["kind"]), data.get("name", data["id"]),
                      data.get("description", ""), data.get("icon", ""),
                      dict(data.get("properties") or {}))


class RemoteMonitor(Monitor):
    """A device the collector reads; ``feed`` gives it each reading."""

    def __init__(self, data: dict, settings) -> None:
        super().__init__(device_info_of(data))
        self.settings = settings
        self._sort_name = data.get("sort_name", "")
        self._described = dict(data.get("described") or self.info.properties)
        self._pending = None
        cpu = data.get("cpu") or {}
        self._thread_names = list(cpu.get("thread_names") or [])
        # The Processor page shows its sensor group when there is one.
        self.temperature_path = "collector" if cpu.get("has_temperature") else None
        modules = data.get("memory_modules")
        self.modules = snapshot_codec.decode(modules) if modules is not None else None
        # Lines up front, as a local monitor defines them: the
        # sidebar and the Overview chart them before the first reading.
        for name, unit in (data.get("history") or {}).items():
            self.history.define(name, unit)

    def sort_name(self) -> str:
        return self._sort_name

    def described_properties(self) -> dict[str, str]:
        return dict(self._described)

    def thread_names(self) -> list[str]:
        return list(self._thread_names)

    def feed(self, data: dict, now: float) -> None:
        """One reading in the old form, on this process's clock ``now``."""
        snap = snapshot_codec.decode(data.get("snapshot"))
        if not dataclasses.is_dataclass(snap):
            return
        self._pending = dataclasses.replace(snap, time=now)
        self.refresh(now)

    def feed_message(self, data: dict, now: float) -> None:
        """One reading from a readings message, on this process's clock."""
        snap = from_protocol.snapshot(self.info.kind.value, data, now)
        if snap is None:
            return
        self._pending = snap
        self.refresh(now)

    def sample(self, now: float):
        snap, self._pending = self._pending, None
        return snap


class Plan:
    """What detection chose for a GPU, as the collector said it."""

    def __init__(self, detail_text: str, explain: str) -> None:
        self._detail_text, self._explain = detail_text, explain

    def detail_text(self) -> str:
        return self._detail_text

    def explain(self) -> str:
        return self._explain


class RemoteDetailBackend(GObject.Object):
    """Stands in for a running detail source (AMD, NVIDIA) for its views:
    ``sample``, ``history``, ``gpu``, ``source_note`` and ``updated``, from
    the GPU's readings."""

    __gsignals__ = {
        "updated": (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    def __init__(self, cls, gpu, settings) -> None:
        super().__init__()
        self.cls = cls
        self.id = cls.id
        self.display_name = cls.display_name
        self.TABS = cls.TABS
        self.gpu = gpu
        self.apu = bool(getattr(gpu, "integrated", False))
        self.settings = settings
        self.source_note = ""
        self.sample = None
        plan = graph_plan(settings)
        self.history = History(plan[0])
        self.history.set_plan(*plan)

    def feed(self, sample, values: dict, units: dict, note: str, now: float) -> None:
        self.sample = sample
        self.source_note = note or self.source_note
        self.history.add(now, values, units)
        self.emit("updated")

    def has_data(self) -> bool:
        return self.sample is not None

    def history_target(self):
        return self.history

    def create_views(self, controller, services):
        # The vendor's own views, given this stand-in as their backend.
        return self.cls.create_views(self, controller, services)

    def set_plan(self, points: int, every: int = 1, step_s: Optional[float] = None) -> None:
        self.history.set_plan(points, every, step_s)


class RemoteIntelDetail(RemoteDetailBackend):
    """intel_gpu_top's stand-in: its views read a history of its raw
    samples (engines, clients), at its own update interval, so it keeps
    one, from the samples in the collector's readings."""

    def __init__(self, cls, gpu, settings) -> None:
        from ..gpu.intel_gpu_top.backend import intel_plan
        from ..gpu.intel_gpu_top.history import History as IntelHistory
        super().__init__(cls, gpu, settings)
        self._plan = lambda: intel_plan(settings)
        self.history = IntelHistory(self._plan()[0])
        self.history.set_plan(*self._plan())
        self.latest: Optional[dict] = None
        self.paused = False
        self.elevated = True          # it runs only with administrator rights here

    @property
    def interval_ms(self) -> int:
        return self.cls.interval_for_settings(self.settings)

    def feed(self, sample, values: dict, units: dict, note: str, now: float) -> None:
        # A reading per update interval; intel_gpu_top keeps its own: a
        # sample already seen isn't added again.
        if not isinstance(sample, dict) or sample == self.latest:
            return
        self.sample = self.latest = sample
        self.source_note = note or self.source_note
        if not self.paused:
            self.history.add(sample)
        self.emit("updated")

    def set_plan(self, *_plan) -> None:
        self.history.set_plan(*self._plan())       # its own interval, not the window's

    def clear(self) -> None:
        self.history.clear()
        self.emit("updated")


def detail_stand_in(cls, gpu, settings) -> RemoteDetailBackend:
    from ..gpu.intel_gpu_top.backend import IntelGpuTopBackend
    return (RemoteIntelDetail if cls is IntelGpuTopBackend else RemoteDetailBackend)(
        cls, gpu, settings)


class RemoteGpuController(RemoteMonitor):
    """A GPU the collector reads, with what the GPU page uses of a
    ``GpuController``."""

    __gsignals__ = {
        "detail-changed": (GObject.SignalFlags.RUN_FIRST, None, (str,)),
    }

    def __init__(self, data: dict, settings,
                 start_elevated: Optional[Callable[["RemoteGpuController"], bool]] = None) -> None:
        """``start_elevated(controller)``: ask for the password, start the
        detail source and hand its output to the collector; False if it
        can't (no helper, no pkexec)."""
        super().__init__(data, settings)
        self.start_elevated = start_elevated
        gpu = data.get("gpu") or {}
        self.gpu = snapshot_codec.decode(gpu.get("info"))
        self.plan = Plan(gpu.get("plan_text", ""), gpu.get("plan_explain", ""))
        self.detail_class = detail_classes().get(gpu.get("detail_source"))
        self._needs_elevation = bool(gpu.get("needs_elevation"))
        self.detail_state = DetailState.UNAVAILABLE
        self.detail_message = ""
        self.detail_can_elevate = False
        self.detail_backend: Optional[RemoteDetailBackend] = None
        self._processes: dict[int, GpuProcessUsage] = {}

    @property
    def needs_elevation(self) -> bool:
        return self._needs_elevation

    @property
    def details_enabled(self) -> bool:
        return self.gpu.pci_slot not in self.settings.get("gpu-details-disabled")

    def set_details_enabled(self, on: bool) -> None:
        """The setting only: the collector starts or stops the source."""
        disabled = [s for s in self.settings.get("gpu-details-disabled")
                    if s != self.gpu.pci_slot]
        if not on:
            disabled.append(self.gpu.pci_slot)
        self.settings.set("gpu-details-disabled", disabled)

    def start_details(self, elevate: bool = False) -> None:
        """The collector runs detail sources, but can't ask for a
        password: for one that needs it (``elevate``), this window asks,
        starts it, and hands its output to the collector, whose readings
        then say how it went."""
        if not elevate:
            log.info("%s: details are the collector's to start", self.info.id)
            return
        if self.start_elevated is not None and self.start_elevated(self):
            self._show_state(DetailState.STARTING, "Waiting for administrator rights")
        else:
            self._show_state(DetailState.FAILED, "Asking for administrator rights needs "
                             "Proccoli's helper and pkexec (reinstall Proccoli)")

    def _show_state(self, state: DetailState, message: str) -> None:
        if (state, message) != (self.detail_state, self.detail_message):
            self.detail_state, self.detail_message = state, message
            self.emit("detail-changed", state.value)

    @property
    def detail_running(self) -> bool:
        return self.detail_state == DetailState.RUNNING and self.detail_backend is not None \
            and self.detail_backend.has_data()

    def summary(self) -> GpuSummary:
        snap = self.latest
        return (snap.summary if snap is not None and snap.summary is not None
                else GpuSummary())

    def process_usage(self) -> dict:
        return self._processes

    def detail_history(self):
        return self.detail_backend.history if self.detail_running else None

    def set_history_plan(self, points: int, every: int = 1,
                         step_s: Optional[float] = None) -> None:
        super().set_history_plan(points, every, step_s)
        if self.detail_backend is not None:
            self.detail_backend.set_plan(points, every, step_s)

    def feed(self, data: dict, now: float) -> None:
        super().feed(data, now)
        self._feed_details(data.get("gpu") or {}, now)

    def feed_message(self, data: dict, now: float) -> None:
        super().feed_message(data, now)
        details = data.get(messages.INTERNAL_GPU) if isinstance(data, dict) else None
        self._feed_details(details if isinstance(details, dict) else {}, now)

    def _feed_details(self, gpu: dict, now: float) -> None:
        """The Details state, sample and per-process use from a reading."""
        self._processes = {int(pid): usage for pid, usage in
                           (snapshot_codec.decode(gpu.get("processes")) or {}).items()
                           if isinstance(usage, GpuProcessUsage)}
        state = DetailState.__members__.get(gpu.get("detail_state", ""), DetailState.UNAVAILABLE)
        if self.detail_class is None and state != DetailState.UNAVAILABLE:
            state = DetailState.UNAVAILABLE           # its views can't be shown here
        message = gpu.get("detail_message", "")
        if state == DetailState.RUNNING:
            if self.detail_backend is None:
                self.detail_backend = detail_stand_in(self.detail_class, self.gpu,
                                                      self.settings)
                self.detail_backend.set_plan(*graph_plan(self.settings))
            snap = self.latest
            self.detail_backend.feed(snapshot_codec.decode(gpu.get("detail_sample")),
                                     snap.detail if snap is not None else {},
                                     snap.detail_units if snap is not None else {},
                                     gpu.get("detail_note", ""), now)
        else:
            self.detail_backend = None
        self._show_state(state, message)


def monitor_for(data: dict, settings, start_elevated=None) -> Monitor:
    failed = data.get("failed")
    if failed is not None:
        return FailedMonitor(device_info_of(data), failed.get("message", ""),
                             failed.get("details", ""))
    if data.get("gpu") is not None:
        return RemoteGpuController(data, settings, start_elevated)
    return RemoteMonitor(data, settings)

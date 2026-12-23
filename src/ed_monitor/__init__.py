"""Public facade for ed-monitor."""

from ed_monitor.adapters.driven.console_sink import ConsoleSink
from ed_monitor.adapters.driven.jsonl_sink import JsonlSink
from ed_monitor.adapters.driven.recording_sink import RecordingSink
from ed_monitor.adapters.driving.monitor_bus import MonitorBus
from ed_monitor.adapters.driving.rules_observer import DecisionObserverAdapter
from ed_monitor.core.domain.exceptions import MonitorValidationError
from ed_monitor.core.domain.record import MetricRecord
from ed_monitor.core.ports.driven.sink_port import MetricSinkPort

MetricSink = MetricSinkPort

__all__ = [
    "ConsoleSink",
    "DecisionObserverAdapter",
    "JsonlSink",
    "MetricRecord",
    "MetricSink",
    "MetricSinkPort",
    "MonitorBus",
    "MonitorValidationError",
    "RecordingSink",
]

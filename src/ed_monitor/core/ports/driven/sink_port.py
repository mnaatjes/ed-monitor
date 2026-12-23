"""Driven port for MetricSinkPort implementations."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ed_monitor.core.domain.record import MetricRecord
from ed_monitor.core.ports.base import DrivenPort


@runtime_checkable
class MetricSinkPort(DrivenPort, Protocol):
    """Port for consuming validated MetricRecord instances."""

    def write(self, record: MetricRecord) -> None: ...

    def flush(self) -> None: ...

    def close(self) -> None: ...

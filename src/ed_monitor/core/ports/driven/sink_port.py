"""Driven port for MetricSink implementations."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ed_monitor.core.domain.record import MetricRecord


@runtime_checkable
class MetricSink(Protocol):
    """Port for consuming validated MetricRecord instances."""

    def write(self, record: MetricRecord) -> None: ...

    def flush(self) -> None: ...

    def close(self) -> None: ...

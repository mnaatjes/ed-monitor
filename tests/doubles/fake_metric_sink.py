"""In-memory test double for MetricSinkPort."""

from __future__ import annotations

from ed_monitor.core.domain.record import MetricRecord
from ed_monitor.core.ports.driven.sink_port import MetricSinkPort


class FakeMetricSinkAdapter(MetricSinkPort):
    """In-memory test double satisfying MetricSinkPort."""

    def __init__(self) -> None:
        self.records: list[MetricRecord] = []

    def write(self, record: MetricRecord) -> None:
        self.records.append(record)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        pass

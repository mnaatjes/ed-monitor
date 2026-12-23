"""In-memory RecordingSink for unit and integration tests."""

from __future__ import annotations

from ed_monitor.core.domain.record import MetricRecord


class RecordingSink:
    """Stores emitted MetricRecord instances in memory for test assertions."""

    def __init__(self) -> None:
        self.records: list[MetricRecord] = []

    def write(self, record: MetricRecord) -> None:
        self.records.append(record)

    def by_kind(self, kind: str) -> list[MetricRecord]:
        return [r for r in self.records if r.kind == kind]

    def by_name(self, name: str) -> list[MetricRecord]:
        return [r for r in self.records if r.name == name]

    def flush(self) -> None:
        pass

    def close(self) -> None:
        pass

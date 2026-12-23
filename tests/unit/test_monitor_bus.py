"""Unit tests for MonitorBus fan-out, filtering, queue overflow, and fault isolation."""

from __future__ import annotations

from ed_monitor import MetricRecord, MonitorBus, RecordingSink


class _FailingSink:
    def write(self, record: MetricRecord) -> None:
        raise RuntimeError("boom")

    def flush(self) -> None:
        raise RuntimeError("flush boom")

    def close(self) -> None:
        raise RuntimeError("close boom")


def test_kinds_filter_and_fault_isolation() -> None:
    bus = MonitorBus()
    decisions = RecordingSink()
    bus.subscribe(_FailingSink())
    bus.subscribe(decisions, kinds={"decision"})

    bus.emit(MetricRecord(timestamp_ns=1, source="ed_probes", kind="timing", name="ms", value=2.0))
    bus.emit(
        MetricRecord(timestamp_ns=2, source="ed_rules", kind="decision", name="vip", value=True)
    )

    assert len(decisions.records) == 1
    assert decisions.records[0].name == "vip"
    assert bus.sink_errors == 2
    bus.close()


def test_queued_drop_oldest_and_drain() -> None:
    bus = MonitorBus()
    sink = RecordingSink()
    bus.subscribe(sink, queued=True, maxsize=2)

    for i in range(1, 4):
        bus.emit(MetricRecord(timestamp_ns=i, source="p", kind="counter", name="c", value=i))

    assert len(sink.records) == 0
    written = bus.drain_queued()
    assert written == 2
    assert [r.value for r in sink.records] == [2, 3]

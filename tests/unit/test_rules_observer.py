"""Unit tests for DecisionObserverAdapter."""

from __future__ import annotations

from dataclasses import dataclass

from ed_monitor import DecisionObserverAdapter, MonitorBus, RecordingSink


@dataclass(frozen=True)
class _FakeDecision:
    policy: str
    matched: bool
    reason: str


def test_decision_observer_adapter_emits_metric_record() -> None:
    bus = MonitorBus()
    sink = RecordingSink()
    bus.subscribe(sink)
    observer = DecisionObserverAdapter(bus, source="ed_rules.ed_connector")

    observer.on_decision(_FakeDecision(policy="vip_discount", matched=True, reason="order_gt_100"))

    assert len(sink.records) == 1
    rec = sink.records[0]
    assert rec.kind == "decision"
    assert rec.source == "ed_rules.ed_connector"
    assert rec.name == "vip_discount"
    assert rec.value is True
    assert rec.detail == "order_gt_100"

"""Adapter normalizing ed-rules Decision objects into MetricRecord."""

from __future__ import annotations

import time
from typing import Protocol

from ed_monitor.adapters.driving.monitor_bus import MonitorBus
from ed_monitor.core.domain.record import MetricRecord


class DecisionLike(Protocol):
    """Structural protocol matching ed-rules Decision(policy, matched, reason)."""

    @property
    def policy(self) -> str: ...

    @property
    def matched(self) -> bool: ...

    @property
    def reason(self) -> str: ...


class DecisionObserverAdapter:
    """Implements ed-rules DecisionObserver and emits scalar MetricRecords."""

    def __init__(self, bus: MonitorBus, *, source: str = "ed_rules") -> None:
        self._bus = bus
        self._source = source

    def on_decision(self, decision: DecisionLike) -> None:
        record = MetricRecord(
            timestamp_ns=time.time_ns(),
            source=self._source,
            kind="decision",
            name=decision.policy,
            value=bool(decision.matched),
            detail=decision.reason,
        )
        self._bus.emit(record)

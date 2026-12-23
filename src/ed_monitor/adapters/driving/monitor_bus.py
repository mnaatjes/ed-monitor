"""Single-bus fan-out and bounded-queue isolation for MetricRecord."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ed_monitor.core.domain.record import MetricRecord

if TYPE_CHECKING:
    from ed_monitor.core.ports.driven.sink_port import MetricSinkPort


@dataclass
class _Subscription:
    sink: MetricSinkPort
    kinds: frozenset[str] | None
    queued: bool
    queue: deque[MetricRecord] = field(default_factory=deque)
    maxsize: int = 1024
    dropped: int = 0


class MonitorBus:
    """Routes validated MetricRecord instances to subscribed MetricSinkPorts."""

    def __init__(self) -> None:
        self._subscriptions: list[_Subscription] = []
        self.sink_errors: int = 0

    def subscribe(
        self,
        sink: MetricSinkPort,
        *,
        kinds: set[str] | frozenset[str] | None = None,
        queued: bool = False,
        maxsize: int = 1024,
    ) -> None:
        """Register a sink with optional kind filtering and bounded drop-oldest queue."""
        if maxsize <= 0:
            raise ValueError("maxsize must be positive")
        kind_filter = frozenset(kinds) if kinds is not None else None
        self._subscriptions.append(
            _Subscription(
                sink=sink,
                kinds=kind_filter,
                queued=queued,
                queue=deque(maxlen=maxsize) if queued else deque(),
                maxsize=maxsize,
            )
        )

    def emit(self, record: MetricRecord) -> None:
        """Publish one MetricRecord to all matching subscriptions."""
        if not isinstance(record, MetricRecord):
            raise TypeError(f"Expected MetricRecord, got {type(record).__name__}")

        for sub in self._subscriptions:
            if sub.kinds is not None and record.kind not in sub.kinds:
                continue
            if sub.queued:
                if len(sub.queue) >= sub.maxsize:
                    sub.dropped += 1
                sub.queue.append(record)
            else:
                self._safe_write(sub.sink, record)

    def drain_queued(self) -> int:
        """Flush queued records to their sinks; returns count written."""
        written = 0
        for sub in self._subscriptions:
            if not sub.queued:
                continue
            while sub.queue:
                record = sub.queue.popleft()
                if self._safe_write(sub.sink, record):
                    written += 1
        return written

    def flush(self) -> None:
        """Drain queued records and flush all subscribed sinks (fault-isolated)."""
        self.drain_queued()
        for sub in self._subscriptions:
            try:
                sub.sink.flush()
            except Exception:
                self.sink_errors += 1

    def close(self) -> None:
        """Flush and close all subscribed sinks (fault-isolated, idempotent)."""
        self.flush()
        for sub in self._subscriptions:
            try:
                sub.sink.close()
            except Exception:
                self.sink_errors += 1

    def _safe_write(self, sink: MetricSinkPort, record: MetricRecord) -> bool:
        try:
            sink.write(record)
            return True
        except Exception:
            self.sink_errors += 1
            return False

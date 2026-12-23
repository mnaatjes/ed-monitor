"""Optional OpenTelemetry (OTLP) sink gated behind the [otel] extra."""

from __future__ import annotations

from typing import Any

from ed_monitor.core.domain.record import MetricRecord


class OtlpSink:
    """Exports MetricRecord instances to an OpenTelemetry Meter."""

    def __init__(self, *, meter: Any | None = None, meter_name: str = "ed_monitor") -> None:
        if meter is None:
            try:
                from opentelemetry import metrics  # type: ignore[import-not-found]
            except ImportError as exc:
                raise ImportError(
                    "OtlpSink requires the [otel] extra: pip install 'ed-monitor[otel]'"
                ) from exc
            meter = metrics.get_meter(meter_name)

        self._meter = meter
        self._counters: dict[str, Any] = {}
        self._histograms: dict[str, Any] = {}
        self._gauges: dict[str, Any] = {}

    def write(self, record: MetricRecord) -> None:
        attrs: dict[str, str | bool] = {"source": record.source, "name": record.name}
        if record.detail is not None:
            attrs["detail"] = record.detail

        if record.kind == "counter":
            counter = self._counters.setdefault(
                record.name, self._meter.create_counter(record.name)
            )
            counter.add(record.value, attributes=attrs)
        elif record.kind == "timing":
            hist = self._histograms.setdefault(
                record.name, self._meter.create_histogram(record.name)
            )
            hist.record(record.value, attributes=attrs)
        elif record.kind == "gauge":
            gauge = self._gauges.setdefault(record.name, self._meter.create_gauge(record.name))
            gauge.set(record.value, attributes=attrs)
        elif record.kind == "decision":
            attrs["matched"] = bool(record.value)
            counter = self._counters.setdefault(
                "ed_rules.decisions", self._meter.create_counter("ed_rules.decisions")
            )
            counter.add(1, attributes=attrs)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        pass

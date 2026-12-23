"""Unit tests for OtlpSink using a mocked OpenTelemetry Meter."""

from __future__ import annotations

from typing import Any

import pytest

from ed_monitor.adapters.driven.otlp_sink import OtlpSink
from ed_monitor.core.domain.record import MetricRecord


class _FakeInstrument:
    def __init__(self, name: str) -> None:
        self.name = name
        self.calls: list[tuple[Any, dict[str, Any]]] = []

    def add(self, value: Any, attributes: dict[str, Any]) -> None:
        self.calls.append((value, attributes))

    def record(self, value: Any, attributes: dict[str, Any]) -> None:
        self.calls.append((value, attributes))

    def set(self, value: Any, attributes: dict[str, Any]) -> None:
        self.calls.append((value, attributes))


class _FakeMeter:
    def __init__(self) -> None:
        self.instruments: dict[str, _FakeInstrument] = {}

    def create_counter(self, name: str) -> _FakeInstrument:
        return self.instruments.setdefault(name, _FakeInstrument(name))

    def create_histogram(self, name: str) -> _FakeInstrument:
        return self.instruments.setdefault(name, _FakeInstrument(name))

    def create_gauge(self, name: str) -> _FakeInstrument:
        return self.instruments.setdefault(name, _FakeInstrument(name))


def test_otlp_sink_routes_all_kinds() -> None:
    meter = _FakeMeter()
    sink = OtlpSink(meter=meter)

    sink.write(MetricRecord(timestamp_ns=1, source="p", kind="counter", name="hits", value=2))
    sink.write(MetricRecord(timestamp_ns=2, source="p", kind="timing", name="ms", value=4.5))
    sink.write(MetricRecord(timestamp_ns=3, source="p", kind="gauge", name="rss", value=100.0))
    sink.write(
        MetricRecord(
            timestamp_ns=4, source="r", kind="decision", name="vip", value=True, detail="gt_100"
        )
    )
    sink.flush()
    sink.close()

    assert meter.instruments["hits"].calls == [(2, {"source": "p", "name": "hits"})]
    assert meter.instruments["ms"].calls == [(4.5, {"source": "p", "name": "ms"})]
    assert meter.instruments["rss"].calls == [(100.0, {"source": "p", "name": "rss"})]
    assert meter.instruments["ed_rules.decisions"].calls == [
        (1, {"source": "r", "name": "vip", "detail": "gt_100", "matched": True})
    ]


def test_otlp_sink_raises_helpful_error_without_otel(monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins

    real_import = builtins.__import__

    def _blocked(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "opentelemetry":
            raise ImportError("No module named 'opentelemetry'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _blocked)
    with pytest.raises(ImportError, match="ed-monitor\\[otel\\]"):
        OtlpSink()

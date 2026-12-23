"""Unit tests for MetricRecord invariants."""

from __future__ import annotations

import math

import pytest

from ed_monitor import MetricRecord, MonitorValidationError


def test_valid_records() -> None:
    t = MetricRecord(timestamp_ns=1, source="ed_probes", kind="timing", name="ingest_ms", value=1.5)
    c = MetricRecord(timestamp_ns=2, source="ed_probes", kind="counter", name="events", value=3)
    g = MetricRecord(timestamp_ns=3, source="ed_probes", kind="gauge", name="rss_mb", value=120.0)
    d = MetricRecord(
        timestamp_ns=4, source="ed_rules", kind="decision", name="vip", value=True, detail="ok"
    )
    assert t.value == 1.5
    assert c.value == 3
    assert g.value == 120.0
    assert d.value is True


def test_invalid_kind_rejected() -> None:
    with pytest.raises(MonitorValidationError, match="INV-MON-KIND-01"):
        MetricRecord(timestamp_ns=1, source="s", kind="log", name="n", value=1)  # type: ignore[arg-type]


def test_non_scalar_or_non_finite_rejected() -> None:
    with pytest.raises(MonitorValidationError, match="INV-MON-VAL-01"):
        MetricRecord(timestamp_ns=1, source="s", kind="gauge", name="n", value={"a": 1})  # type: ignore[arg-type]
    with pytest.raises(MonitorValidationError, match="INV-MON-VAL-01"):
        MetricRecord(timestamp_ns=1, source="s", kind="gauge", name="n", value=math.nan)
    with pytest.raises(MonitorValidationError, match="INV-MON-VAL-01"):
        MetricRecord(timestamp_ns=1, source="s", kind="gauge", name="n", value=math.inf)


def test_kind_to_type_pairing() -> None:
    with pytest.raises(MonitorValidationError, match="INV-MON-VAL-02"):
        MetricRecord(timestamp_ns=1, source="s", kind="decision", name="n", value=1)
    with pytest.raises(MonitorValidationError, match="INV-MON-VAL-02"):
        MetricRecord(timestamp_ns=1, source="s", kind="counter", name="n", value=True)


def test_identity_invariants() -> None:
    with pytest.raises(MonitorValidationError, match="INV-MON-ID-01"):
        MetricRecord(timestamp_ns=0, source="s", kind="counter", name="n", value=1)
    with pytest.raises(MonitorValidationError, match="INV-MON-ID-01"):
        MetricRecord(timestamp_ns=1, source="  ", kind="counter", name="n", value=1)
    with pytest.raises(MonitorValidationError, match="INV-MON-ID-01"):
        MetricRecord(timestamp_ns=1, source="s", kind="counter", name="", value=1)

"""Scalar-only MetricRecord domain model and invariants."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from ed_monitor.core.domain.exceptions import MonitorValidationError

MetricKind = Literal["timing", "counter", "gauge", "decision"]
VALID_KINDS: frozenset[str] = frozenset({"timing", "counter", "gauge", "decision"})


@dataclass(frozen=True, slots=True)
class MetricRecord:
    """Immutable, flat, scalar-only observability record."""

    timestamp_ns: int
    source: str
    kind: MetricKind
    name: str
    value: float | int | bool
    detail: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in VALID_KINDS:
            raise MonitorValidationError(
                f"INV-MON-KIND-01: invalid kind {self.kind!r}; "
                f"expected one of {sorted(VALID_KINDS)}"
            )
        if (
            isinstance(self.timestamp_ns, bool)
            or not isinstance(self.timestamp_ns, int)
            or self.timestamp_ns <= 0
        ):
            raise MonitorValidationError(
                f"INV-MON-ID-01: timestamp_ns must be a positive int, got {self.timestamp_ns!r}"
            )
        if not isinstance(self.source, str) or not self.source.strip():
            raise MonitorValidationError("INV-MON-ID-01: source must be a non-empty string")
        if not isinstance(self.name, str) or not self.name.strip():
            raise MonitorValidationError("INV-MON-ID-01: name must be a non-empty string")

        if not isinstance(self.value, int | float | bool):
            raise MonitorValidationError(
                f"INV-MON-VAL-01: value must be int | float | bool, got {type(self.value).__name__}"
            )
        if isinstance(self.value, float) and not math.isfinite(self.value):
            raise MonitorValidationError(
                f"INV-MON-VAL-01: float value must be finite, got {self.value!r}"
            )

        if self.kind == "decision" and not isinstance(self.value, bool):
            raise MonitorValidationError(
                f"INV-MON-VAL-02: kind='decision' requires bool value, "
                f"got {type(self.value).__name__}"
            )
        if self.kind != "decision" and isinstance(self.value, bool):
            raise MonitorValidationError(
                f"INV-MON-VAL-02: kind={self.kind!r} requires int | float, not bool"
            )

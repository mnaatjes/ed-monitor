"""Human-readable ConsoleSink for local development."""

from __future__ import annotations

import sys
from typing import TextIO

from ed_monitor.core.domain.record import MetricRecord


class ConsoleSink:
    """Formats each MetricRecord as a compact single line."""

    def __init__(self, stream: TextIO | None = None) -> None:
        self._stream = stream if stream is not None else sys.stderr

    def write(self, record: MetricRecord) -> None:
        detail = f" ({record.detail})" if record.detail else ""
        self._stream.write(
            f"[{record.kind}] {record.source} {record.name}={record.value}{detail}\n"
        )

    def flush(self) -> None:
        self._stream.flush()

    def close(self) -> None:
        self.flush()

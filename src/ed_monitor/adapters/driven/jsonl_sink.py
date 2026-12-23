"""Append-only JSONL file sink for offline analysis."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import TextIO

from ed_monitor.core.domain.record import MetricRecord


class JsonlSink:
    """Writes one JSON-serialized MetricRecord per line."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._fh: TextIO | None = self._path.open("a", encoding="utf-8")

    def write(self, record: MetricRecord) -> None:
        if self._fh is None:
            return
        self._fh.write(json.dumps(asdict(record)) + "\n")

    def flush(self) -> None:
        if self._fh is not None:
            self._fh.flush()

    def close(self) -> None:
        if self._fh is not None:
            self._fh.flush()
            self._fh.close()
            self._fh = None

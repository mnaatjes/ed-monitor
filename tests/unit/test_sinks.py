"""Unit tests for ConsoleSink, JsonlSink, and RecordingSink."""

from __future__ import annotations

import io
import json
from pathlib import Path

from ed_monitor import ConsoleSink, JsonlSink, MetricRecord, RecordingSink


def test_recording_sink_helpers() -> None:
    sink = RecordingSink()
    sink.write(MetricRecord(timestamp_ns=1, source="s", kind="timing", name="a", value=1.0))
    sink.write(MetricRecord(timestamp_ns=2, source="s", kind="decision", name="b", value=True))
    assert len(sink.by_kind("decision")) == 1
    assert len(sink.by_name("a")) == 1


def test_console_sink_formats_line() -> None:
    buf = io.StringIO()
    sink = ConsoleSink(stream=buf)
    sink.write(
        MetricRecord(
            timestamp_ns=1,
            source="ed_rules",
            kind="decision",
            name="vip",
            value=True,
            detail="gt_100",
        )
    )
    sink.close()
    assert buf.getvalue().strip() == "[decision] ed_rules vip=True (gt_100)"


def test_jsonl_sink_writes_and_closes_idempotently(tmp_path: Path) -> None:
    out = tmp_path / "metrics.jsonl"
    sink = JsonlSink(out)
    sink.write(MetricRecord(timestamp_ns=1, source="s", kind="counter", name="hits", value=5))
    sink.flush()
    sink.close()
    sink.close()

    lines = out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    parsed = json.loads(lines[0])
    assert parsed["name"] == "hits"
    assert parsed["value"] == 5

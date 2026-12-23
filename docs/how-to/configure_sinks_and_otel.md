---
title: "How-To: Configure Sinks and Optional OTLP Export"
tags: ["how-to", "ed-monitor", "sinks", "otel"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# How-To: Configure Sinks and Optional OTLP Export

## 1. Write Metrics to a JSONL File

```python
from ed_monitor import JsonlSink, MonitorBus

bus = MonitorBus()
bus.subscribe(JsonlSink("logs/metrics.jsonl"))
```

## 2. Isolate Slow Network Sinks (`[otel]` Extra)

Install the optional OpenTelemetry extra:

```bash
pip install "ed-monitor[otel]"
```

Attach `OtlpSink` with `queued=True` so network back-pressure never blocks your live pipeline:

```python
from ed_monitor import MonitorBus
from ed_monitor.adapters.driven.otlp_sink import OtlpSink

bus = MonitorBus()
bus.subscribe(OtlpSink(), queued=True, maxsize=2048)
```

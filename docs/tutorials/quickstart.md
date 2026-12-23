---
title: "Quickstart: Observing Metrics and Decisions with ed-monitor"
tags: ["tutorial", "ed-monitor", "quickstart"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# Quickstart: Observing Metrics and Decisions with `ed-monitor`

## 1. Create a Bus and Attach a Sink

```python
import time
from ed_monitor import ConsoleSink, MetricRecord, MonitorBus

bus = MonitorBus()
bus.subscribe(ConsoleSink())

bus.emit(
    MetricRecord(
        timestamp_ns=time.time_ns(),
        source="ed_probes.demo",
        kind="timing",
        name="apply_event_ms",
        value=3.2,
        detail="FSDJump",
    )
)
bus.close()
```

## 2. Observe `ed-rules` Decisions

```python
from ed_monitor import DecisionObserverAdapter, RecordingSink

sink = RecordingSink()
bus.subscribe(sink, kinds={"decision"})
observer = DecisionObserverAdapter(bus, source="ed_rules.ed_connector")
# Pass `observer` into `evaluate_rules(ctx, table, observer=observer)`
```

---
title: "Explanation: Scalar-Only Observability Boundary"
tags: ["explanation", "ed-monitor", "architecture"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# Explanation: Scalar-Only Observability Boundary

`ed-monitor` enforces a strict **scalar-only** boundary (`int | float | bool`) on `MetricRecord.value`.

* **Why no nested DTOs or raw JSON?** Carrying full `ed-models` or `GameState` snapshots forces sinks to unwrap domain schemas and adds serialization overhead to the live telemetry pipeline.
* **Producer-boundary normalization:** Producers (`ed-probes` and `DecisionObserverAdapter`) extract scalar timings, counts, gauges, and booleans *before* calling `MonitorBus.emit(...)`, keeping `MonitorBus` and all sinks simple, fast, and stdlib-only.

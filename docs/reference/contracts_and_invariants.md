---
title: "Reference: Contracts and Invariants"
tags: ["reference", "ed-monitor", "invariants", "contracts"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# Reference: Contracts and Invariants

## 1. `MetricRecord` Invariants

| ID | Rule |
| :--- | :--- |
| **`INV-MON-KIND-01`** | `kind` must be `"timing"`, `"counter"`, `"gauge"`, or `"decision"`. |
| **`INV-MON-VAL-01`** | `value` must be a finite scalar (`int \| float \| bool`). |
| **`INV-MON-VAL-02`** | `"decision"` requires `bool`; `"timing"`, `"counter"`, `"gauge"` require `int \| float` (not `bool`). |
| **`INV-MON-ID-01`** | `source` and `name` must be non-empty strings; `timestamp_ns > 0`. |

## 2. Sink & Dependency Invariants

| ID | Rule |
| :--- | :--- |
| **`INV-MON-SNK-01`** | Sink errors during `write`/`flush`/`close` never crash `MonitorBus.emit(...)`. |
| **`INV-MON-SNK-02`** | `MetricRecord` is frozen; sinks never mutate records. |
| **`INV-MON-SNK-03`** | `flush()` and `close()` are idempotent. |
| **`INV-MON-DEP-01`** | Core `ed-monitor` imports Python stdlib only. |
| **`INV-MON-DEP-02`** | `opentelemetry` is isolated to `otlp_sink.py` (`[otel]` extra). |

---
title: "ADR 0001: Scalar-Only Observability Core Architecture (ed-monitor)"
tags: ["adr", "architecture", "ed-monitor", "observability", "sinks", "invariants"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
status: "accepted"
---

# ADR 0001: Scalar-Only Observability Core Architecture (`ed-monitor`)

* **Status:** Accepted
* **Date:** 2026-12-23
* **Deciders:** `@mnaatjes`
* **Upstream Reference:** `ed-integration-smoke` ADR 0033 & RFC 0013

## 1. Context and Problem Statement

The `ed-*` fleet needs a lightweight, stdlib-only observability harness to track runtime latencies, resource gauges, and `ed-rules` decision outcomes without introducing nested-DTO unwrapping, multiple redundant event buses, or game-data warehousing bloat.

## 2. Decision Drivers

1. **Minimal Core:** Keep `ed-monitor` small, stdlib-only, and free of heavy profiling or system dependencies in its core wheel.
2. **One Data-Shape, One Bus, One Sink Port:** Eliminate per-source payload unwrapping and separate decision/metric buses.
3. **Strict Scope Boundary:** Reject raw JSON, hydrated `ed-models`, and `GameState` snapshots; `ed-monitor` handles scalar metrics only.

## 3. Considered Options

1. **Generic `payload: Mapping[str, Any]` envelope + separate `DecisionBus`** — Requires consumer branching/unwrapping and duplicates queue/back-pressure logic.
2. **Multi-shape bus supporting both scalar metrics and full game-data payloads** — Violates scope and turns `ed-monitor` into a data warehouse.
3. **3-component scalar-only core (`MetricRecord`, `MonitorBus`, `MetricSink`) (Chosen)** — Normalizes all inputs at the producer boundary into one flat, invariant-enforced record.

## 4. Decision Outcome

`ed-monitor` core consists strictly of **three** components:

1. **`MetricRecord` (`core/domain/`):** Immutable flat dataclass (`timestamp_ns`, `source`, `kind`, `name`, `value`, `detail`) enforced in `__post_init__`:
   * **`INV-MON-KIND-01`:** `kind` must be one of `"timing"`, `"counter"`, `"gauge"`, `"decision"`.
   * **`INV-MON-VAL-01`:** `value` must be a scalar (`int | float | bool`), never `dict`, `list`, `str`, or `None`; `float` values must be finite (no `NaN`/`Inf`).
   * **`INV-MON-VAL-02`:** `"decision"` requires `bool`; `"timing"`, `"counter"`, `"gauge"` require `int | float` and **not** `bool`.
   * **`INV-MON-ID-01`:** `source` and `name` must be non-empty strings; `timestamp_ns` must be `> 0`.
2. **`MonitorBus` (`adapters/driving/`):** Single entry point `emit(record: MetricRecord) -> None`, synchronous fan-out by default, optional bounded drop-oldest queue for slow I/O sinks, and `kinds` subscription filtering.
3. **`MetricSink` (`core/ports/` + `adapters/driven/`):** `write(record)`, `flush()`, `close()` enforced by `INV-MON-SNK-01` (fault-isolated), `INV-MON-SNK-02` (read-only), and `INV-MON-SNK-03` (idempotent lifecycle), implemented by `ConsoleSink`, `JsonlSink`, `RecordingSink`, and optional `OtlpSink` (`[otel]` extra).

`ed-monitor` also provides a thin `DecisionObserver` adapter converting `ed-rules` `Decision` objects into `MetricRecord(kind="decision", ...)`.

### Producer Boundary Normalization

The **producer boundary** is the adapter/builder layer **before** `MonitorBus.emit(...)` is called—specifically:

* **`ed-probes`** (`timing_record`, `gauge_record`, `counter_record` builders) for instrumentation.
* **`ed-monitor`'s `DecisionObserver` adapter** for `ed-rules` `Decision` objects.

Normalization follows a fixed 4-step procedure:
1. Capture `timestamp_ns` (`time.time_ns()` / `time.monotonic_ns()`).
2. Extract scalar `value` (`float | int | bool`)—never copy raw JSON or nested DTOs.
3. Attach `source`, `kind`, `name`, and optional `detail`.
4. Construct `MetricRecord(...)`, which validates all `INV-MON-*` invariants in `__post_init__` before calling `MonitorBus.emit(record)`.

### Dependency & Enforcement Invariants

* **`INV-MON-DEP-01` (Stdlib-Only Core):** `ed-monitor` core (`core/` and `adapters/driven/console_sink.py`, `jsonl_sink.py`, `recording_sink.py`) imports **only** Python standard library modules.
* **`INV-MON-DEP-02` (Gated Extras):** Third-party SDKs (`opentelemetry-*`) are strictly gated behind the optional `[otel]` extra in `pyproject.toml` and isolated in `adapters/driven/otlp_sink.py`.
* **Enforcement:** `pyproject.toml` (`dependencies = []`), `import-linter` / `tests/architecture/test_boundaries.py` AST import checks, and `MetricRecord.__post_init__` runtime validation.

## 5. Validation & Touchpoints

* **Upstream Producers:** `ed-probes` and `ed-rules` (via `DecisionObserver` adapter) both target `emit(MetricRecord)`.
* **Diataxis Documentation (During Implementation):** `docs/tutorials/` (quickstart), `docs/how-to/` (configuring sinks & `[otel]`), `docs/reference/` (`MetricRecord`, `MonitorBus`, `MetricSink` contracts & invariants), and `docs/explanation/` (scalar-only boundary).
* **Verification:** `ruff check .`, `mypy src/`, and `pytest` (including `tests/architecture/test_boundaries.py`).

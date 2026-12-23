---
title: "SDD-001: Scalar-Only Observability Core Implementation (ed-monitor)"
status: "draft"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
related_adrs: ["architecture/adr/0001_scalar_observability_core_architecture.md"]
related_rfcs: []
---

# SDD-001: Scalar-Only Observability Core Implementation (`ed-monitor`)

## 1. Executive Summary & Justification

This SDD specifies the complete implementation of `ed-monitor` as a minimal, stdlib-only hexagonal observability core consisting of three components: `MetricRecord`, `MonitorBus`, and `MetricSink` implementations (`ConsoleSink`, `JsonlSink`, `RecordingSink`, and optional `OtlpSink`).

* **Why not `logging` or a multi-shape event warehouse?** Python `logging` does not enforce typed scalar contracts for SLI/graphing sinks, while carrying raw JSON or `ed-models` payloads reintroduces nested-DTO unwrapping and serialization overhead.
* **Producer Boundary Rule:** All inputs normalize into `MetricRecord` at the producer boundary (`ed-probes` builders or `ed-monitor`'s `DecisionObserver` adapter) *before* calling `MonitorBus.emit(record)`.

## 2. Structural & Dynamic Models

### 2.1 Structural Model (Hexagonal Layout)

```mermaid
flowchart TB
    subgraph Driving["adapters/driving/"]
        BUS["monitor_bus.py (MonitorBus)"]
        OBS["rules_observer.py (DecisionObserverAdapter)"]
    end

    subgraph Core["core/"]
        REC["domain/record.py (MetricRecord + INV-MON-*)"]
        EXC["domain/exceptions.py (MonitorValidationError)"]
        SNK["ports/driven/sink_port.py (MetricSink Protocol)"]
    end

    subgraph Driven["adapters/driven/"]
        CON["console_sink.py (ConsoleSink)"]
        JSONL["jsonl_sink.py (JsonlSink)"]
        RECS["recording_sink.py (RecordingSink)"]
        OTLP["otlp_sink.py (OtlpSink, optional [otel])"]
    end

    BUS --> REC
    BUS --> SNK
    OBS --> BUS
    REC --> EXC
    CON -.-> SNK
    JSONL -.-> SNK
    RECS -.-> SNK
    OTLP -.-> SNK
```

### 2.2 Dynamic Flow (Producer Boundary Normalization & Fault-Isolated Fan-Out)

```mermaid
sequenceDiagram
    participant Prod as Producer (ed-probes / DecisionObserverAdapter)
    participant Rec as MetricRecord.__post_init__
    participant Bus as MonitorBus
    participant Sink as MetricSink

    Prod->>Rec: MetricRecord(timestamp_ns, source, kind, name, value, detail)
    Rec-->>Prod: Validate INV-MON-KIND-01, VAL-01, VAL-02, ID-01
    Prod->>Bus: emit(record)
    loop Each subscription matching record.kind
        alt Synchronous sink
            Bus->>Sink: write(record) (try/except fault-isolated)
        else Bounded queue sink (e.g. OtlpSink)
            Bus->>Bus: enqueue_drop_oldest(record)
        end
    end
```

## 3. Detailed Component Specifications

### 3.1 `MetricRecord` (`src/ed_monitor/core/domain/record.py`)

* Immutable `@dataclass(frozen=True, slots=True)`:
  * `timestamp_ns: int`
  * `source: str`
  * `kind: Literal["timing", "counter", "gauge", "decision"]`
  * `name: str`
  * `value: float | int | bool`
  * `detail: str | None = None`
* `__post_init__` enforces:
  * `INV-MON-KIND-01`: `kind in {"timing", "counter", "gauge", "decision"}`
  * `INV-MON-VAL-01`: `isinstance(value, (int, float, bool))` and `math.isfinite(value)` if `float`
  * `INV-MON-VAL-02`: `isinstance(value, bool)` iff `kind == "decision"`
  * `INV-MON-ID-01`: `bool(source.strip())`, `bool(name.strip())`, `timestamp_ns > 0`

### 3.2 `MetricSink` Port & Sinks (`core/ports/driven/sink_port.py`, `adapters/driven/`)

* `MetricSink(Protocol)`: `write(record: MetricRecord) -> None`, `flush() -> None`, `close() -> None`.
* `ConsoleSink`: Writes compact formatted lines to `stderr`/`stdout`.
* `JsonlSink`: Appends `json.dumps(asdict(record)) + "\n"` to a `.jsonl` path with `flush()` and idempotent `close()`.
* `RecordingSink`: Appends to in-memory `list[MetricRecord]` with `by_kind(kind)` and `by_name(name)` helpers.
* `OtlpSink` (`[otel]` extra): Maps `timing`/`counter`/`gauge` to OpenTelemetry SDK instruments (`value` = metric, `source`/`name`/`detail` = attributes).

### 3.3 `MonitorBus` & `DecisionObserverAdapter` (`adapters/driving/`)

* `MonitorBus.subscribe(sink: MetricSink, *, kinds: set[str] | None = None, queued: bool = False, maxsize: int = 1024)`
* `MonitorBus.emit(record: MetricRecord) -> None`: Validates `isinstance(record, MetricRecord)`, fans out to matching sinks, catches and swallows/counts sink exceptions (`INV-MON-SNK-01`), and uses drop-oldest bounded `deque` when `queued=True`.
* `DecisionObserverAdapter.on_decision(decision)`: Normalizes `Decision(policy, matched, reason)` into `MetricRecord(timestamp_ns=time.time_ns(), source=..., kind="decision", name=decision.policy, value=bool(decision.matched), detail=decision.reason)`.

### 3.4 Dependency & Enforcement (`INV-MON-DEP-01`, `INV-MON-DEP-02`)

* `pyproject.toml`: `dependencies = []`; `[project.optional-dependencies] otel = ["opentelemetry-api>=1.25", "opentelemetry-sdk>=1.25", "opentelemetry-exporter-otlp>=1.25"]`.
* `tests/architecture/test_boundaries.py`: AST scan verifying `core/` and core sinks import only stdlib modules, and `adapters/driven/otlp_sink.py` is the sole module allowed to import `opentelemetry`.

## 4. Phased Implementation & Testing Sequencing

1. **Milestone 1 (Domain & Port Core):** Implement `MetricRecord`, `MonitorValidationError`, `MetricSink` protocol, and unit tests for all `INV-MON-*` invariants.
2. **Milestone 2 (`MonitorBus` & Core Sinks):** Implement `MonitorBus` (sync fan-out, `kinds` filter, bounded drop-oldest queue, `INV-MON-SNK-01` fault isolation), `ConsoleSink`, `JsonlSink`, and `RecordingSink` with tests.
3. **Milestone 3 (`DecisionObserverAdapter`, `OtlpSink` & Boundary Tests):** Implement `DecisionObserverAdapter`, optional `OtlpSink`, AST stdlib-only tests (`INV-MON-DEP-01/02`), and 4-quadrant Diataxis docs (`docs/tutorials/`, `docs/how-to/`, `docs/reference/`, `docs/explanation/`).
4. **Milestone 4 (Full Verification):** Run `.venv/bin/ruff check .`, `.venv/bin/mypy src/`, and `.venv/bin/pytest`.

---
title: "SDD-002: Optional OtlpSink, AST Dependency Enforcement, and Diataxis Docs"
status: "draft"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
related_adrs: ["architecture/adr/0002_otlp_sink_ast_enforcement_and_diataxis_docs.md"]
related_rfcs: []
---

# SDD-002: Optional `OtlpSink`, AST Dependency Enforcement, and Diataxis Docs

## 1. Executive Summary & Justification

This SDD specifies the three remaining deliverables to complete `ed-monitor` v0.1.0: `OtlpSink` (`[otel]` extra), AST stdlib-only enforcement (`INV-MON-DEP-01/02`), and 4-quadrant Diataxis documentation.

## 2. Structural & Dynamic Models

### 2.1 Structural Model

```mermaid
flowchart LR
    PY["pyproject.toml ([otel] extra)"] --> OTLP["adapters/driven/otlp_sink.py (OtlpSink)"]
    AST["tests/unit/test_stdlib_only.py"] -. "AST scan (INV-MON-DEP-01/02)" .-> SRC["src/ed_monitor/"]
    DOCS["docs/ (tutorials, how-to, reference, explanation)"]
```

### 2.2 Dynamic Flow (`OtlpSink` Metric Mapping)

```mermaid
sequenceDiagram
    participant Bus as MonitorBus (queued=True)
    participant Sink as OtlpSink
    participant OTel as OpenTelemetry Meter

    Bus->>Sink: write(MetricRecord)
    alt kind == "counter"
        Sink->>OTel: counter.add(value, attributes={source, name, detail})
    else kind == "timing" or "gauge"
        Sink->>OTel: histogram/gauge.record(value, attributes={source, name, detail})
    else kind == "decision"
        Sink->>OTel: counter.add(1, attributes={source, name, matched, detail})
    end
```

## 3. Component Specifications

1. **`pyproject.toml` & `OtlpSink` (`src/ed_monitor/adapters/driven/otlp_sink.py`):**
   * Add `[project.optional-dependencies] otel = ["opentelemetry-api>=1.25", "opentelemetry-sdk>=1.25", "opentelemetry-exporter-otlp>=1.25"]`.
   * `OtlpSink` implements `MetricSinkPort` (`write`, `flush`, `close`), importing `opentelemetry` lazily inside `__init__` with a clear `ImportError` if `[otel]` is missing.
2. **AST Stdlib-Only Test (`tests/unit/test_stdlib_only.py`):**
   * Walks `src/ed_monitor/**/*.py` using `ast.parse`, checks `Import` / `ImportFrom` top-level module names against `sys.stdlib_module_names | {"ed_monitor"}`, allowing `"opentelemetry"` only in `otlp_sink.py`.
3. **Diataxis Documentation (`docs/`):**
   * `docs/tutorials/quickstart.md`
   * `docs/how-to/configure_sinks_and_otel.md`
   * `docs/reference/contracts_and_invariants.md`
   * `docs/explanation/scalar_only_observability.md`

## 4. Phased Implementation & Verification Sequencing

1. **Milestone 1:** Add `OtlpSink` + `[otel]` extra + unit tests (mocked `Meter`).
2. **Milestone 2:** Add `tests/unit/test_stdlib_only.py` (`INV-MON-DEP-01/02`).
3. **Milestone 3:** Author 4 Diataxis docs and run full CI (`lint-imports`, `pytest tests/architecture/`, `ruff`, `mypy`, `pytest tests/unit/`).

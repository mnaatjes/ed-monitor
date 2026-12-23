---
title: "ADR 0002: Optional OtlpSink, AST Dependency Enforcement, and Diataxis Docs"
tags: ["adr", "architecture", "ed-monitor", "otel", "ast", "diataxis"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
status: "accepted"
---

# ADR 0002: Optional `OtlpSink`, AST Dependency Enforcement, and Diataxis Docs

* **Status:** Accepted
* **Date:** 2026-12-23
* **Deciders:** `@mnaatjes`
* **Extends:** `architecture/adr/0001_scalar_observability_core_architecture.md`

## 1. Context and Problem Statement

`ed-monitor` core is implemented, but three items from ADR 0001 remain open:

1. Optional OpenTelemetry export (`OtlpSink`) without polluting the stdlib-only core wheel.
2. Automated AST enforcement of `INV-MON-DEP-01` and `INV-MON-DEP-02`.
3. End-user Diataxis documentation across `docs/`.

## 2. Decision Drivers

1. **Zero Core Bloat:** Installing `ed-monitor` without extras must pull zero third-party packages.
2. **Automated Guardrails:** CI must fail if any core module imports non-stdlib packages.
3. **Clear Operator Docs:** Users need quickstart, sink configuration, contract reference, and scalar-only rationale.

## 3. Considered Options

1. **Require `opentelemetry-*` in core `dependencies`** — Violates `INV-MON-DEP-01`.
2. **Gate `opentelemetry-*` behind `[otel]` extra, enforce via AST test, and publish 4-quadrant Diataxis docs (Chosen)** — Preserves stdlib-only core and automates compliance.

## 4. Decision Outcome

1. **`OtlpSink` (`[otel]` extra):** Isolated in `src/ed_monitor/adapters/driven/otlp_sink.py` with lazy/optional import error if `[otel]` is not installed.
2. **AST Dependency Test:** `tests/unit/test_stdlib_only.py` parses `src/ed_monitor/` via `ast` and verifies only `sys.stdlib_module_names` (plus `ed_monitor.*`) are imported outside `otlp_sink.py`.
3. **Diataxis Docs:** Populate `docs/tutorials/`, `docs/how-to/`, `docs/reference/`, and `docs/explanation/`.

## 5. Validation & Touchpoints

* `ruff check .`, `mypy src/ tests/unit/`, `pytest tests/unit/`, `lint-imports`, and `pytest tests/architecture/`.

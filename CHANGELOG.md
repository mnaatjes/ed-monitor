# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Initial hexagonal repository scaffold via `python-hexagonal-template`.
- Unified Process (`architecture/`) and Diataxis (`docs/`) skeletons.
- `MetricRecord` scalar-only domain model with `INV-MON-KIND-01`, `INV-MON-VAL-01`, `INV-MON-VAL-02`, and `INV-MON-ID-01` invariants.
- `MonitorBus` with synchronous fan-out, `kinds` filtering, bounded drop-oldest queue, and `INV-MON-SNK-01` fault isolation.
- `MetricSinkPort` (`INV-MON-SNK-01..03`) with `ConsoleSink`, `JsonlSink`, `RecordingSink`, and optional `OtlpSink` (`[otel]` extra).
- `DecisionObserverAdapter` for `ed-rules` `Decision` normalization.
- AST stdlib-only dependency enforcement (`INV-MON-DEP-01`, `INV-MON-DEP-02`).
- 4-quadrant Diataxis documentation (`docs/tutorials/`, `docs/how-to/`, `docs/reference/`, `docs/explanation/`).

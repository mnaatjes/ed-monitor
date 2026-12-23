"""Domain exceptions for ed-monitor."""


class DomainError(Exception):
    """Base exception for all domain-level errors."""


class MonitorValidationError(DomainError, ValueError):
    """Raised when a MetricRecord violates scalar or identity invariants."""


DomainValidationError = MonitorValidationError

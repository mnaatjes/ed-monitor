"""Domain exceptions for ed-monitor."""


class MonitorValidationError(ValueError):
    """Raised when a MetricRecord violates scalar or identity invariants."""


DomainValidationError = MonitorValidationError

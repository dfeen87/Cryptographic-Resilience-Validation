"""Errors raised by the public assessment boundary."""


class AssessmentError(Exception):
    """Base class for SDK errors."""


class ValidationError(AssessmentError):
    """The input does not satisfy the documented contract."""


class UnsupportedSchemaVersion(ValidationError):
    """The SDK does not implement the requested schema version."""


class ResourceLimitError(AssessmentError):
    """A deterministic input or computational limit was reached."""


class ComputationError(AssessmentError):
    """The engine failed to produce a usable result."""

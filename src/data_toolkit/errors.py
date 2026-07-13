class ToolkitError(Exception):
    """Base class for safe user-facing domain failures."""


class ValidationError(ToolkitError):
    """Input failed a documented validation rule."""


class ExtractionError(ToolkitError):
    """A page could not be extracted safely."""


class DecodeError(ToolkitError):
    """Encoded data could not be decoded as requested."""

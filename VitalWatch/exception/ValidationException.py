from exception.VitalWatchException import VitalWatchException


class ValidationException(VitalWatchException):
    """Raised when supplied data fails application validation."""

    def __init__(self, message="The supplied data is invalid", *, field=None, value=None):
        self.field = field
        self.value = value
        if field:
            message = f"{field}: {message}"
        super().__init__(message)

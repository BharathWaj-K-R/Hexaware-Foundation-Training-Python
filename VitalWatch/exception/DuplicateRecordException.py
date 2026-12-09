from exception.VitalWatchException import VitalWatchException


class DuplicateRecordException(VitalWatchException):
    """Raised when an operation attempts to create a duplicate record."""

    def __init__(self, message="A record with the same unique value already exists", *, entity=None):
        self.entity = entity
        if entity:
            message = f"Duplicate {entity}: {message}"
        super().__init__(message)

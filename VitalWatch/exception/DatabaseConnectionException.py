from exception.VitalWatchException import VitalWatchException


class DatabaseConnectionException(VitalWatchException):
    """Raised when a database connection or database operation cannot proceed."""

    def __init__(self, message="Database connection failed", *, database=None):
        self.database = database
        prefix = f"{database} database: " if database else ""
        super().__init__(prefix + str(message))

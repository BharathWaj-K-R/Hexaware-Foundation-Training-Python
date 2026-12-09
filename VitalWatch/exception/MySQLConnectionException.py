from exception.DatabaseConnectionException import DatabaseConnectionException


class MySQLConnectionException(DatabaseConnectionException):
    """Raised for MySQL-specific connection failures."""

    def __init__(self, message="MySQL connection failed"):
        super().__init__(message, database="MySQL")

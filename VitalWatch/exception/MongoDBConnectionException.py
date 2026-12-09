from exception.DatabaseConnectionException import DatabaseConnectionException


class MongoDBConnectionException(DatabaseConnectionException):
    """Raised for MongoDB-specific connection failures."""

    def __init__(self, message="MongoDB connection failed"):
        super().__init__(message, database="MongoDB")

class VitalWatchException(Exception):
    """Base class for all expected VitalWatch application errors."""

    def __init__(self, message="An unexpected VitalWatch error occurred"):
        self.message = str(message)
        super().__init__(self.message)

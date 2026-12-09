from exception.VitalWatchException import VitalWatchException


class AlertNotFoundException(VitalWatchException):
    """Raised when a requested clinical alert does not exist."""

    def __init__(self, message="Alert was not found", *, alert_id=None):
        self.alert_id = alert_id
        if alert_id is not None:
            message = f"Alert with ID {alert_id} was not found."
        super().__init__(message)

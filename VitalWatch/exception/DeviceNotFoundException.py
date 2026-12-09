from exception.VitalWatchException import VitalWatchException


class DeviceNotFoundException(VitalWatchException):
    """Raised when a requested monitoring device does not exist."""

    def __init__(self, message="Device was not found", *, device_id=None):
        self.device_id = device_id
        if device_id is not None:
            message = f"Device with ID {device_id} was not found."
        super().__init__(message)

from exception.VitalWatchException import VitalWatchException


class DeviceOfflineException(VitalWatchException):
    """Raised when an operation requires a device that is not online."""

    def __init__(self, message="Device is offline", *, device_id=None, status=None):
        self.device_id = device_id
        self.status = status
        if device_id is not None:
            state = status or "offline"
            message = f"Device {device_id} is {state}."
        super().__init__(message)
